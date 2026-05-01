from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from Aws import Aws
from GoDaddy import GoDaddy
import threading
import time
from datetime import datetime
import uuid
import hashlib
import secrets
from functools import wraps

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # Generate a secure secret key

# In-memory storage for domains and users (no database)
domains_storage = {}
users_storage = {}  # Format: {username: {password_hash, email, created_at}}

# Background checker thread
checker_thread = None
checker_running = False


# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return jsonify({'status': 'error', 'message': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


def hash_password(password):
    """Hash a password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()


def check_domain_compliance(domain_config):
    """Check nameserver compliance for a single domain"""
    try:
        godaddy_client = GoDaddy(domain_config['godaddy_api_key'], domain_config['godaddy_api_secret'])
        aws_client = Aws(domain_config['aws_access_key'], domain_config['aws_secret_key'])
        
        godaddy_nameservers = []
        aws_nameservers = []
        errors = []
        
        try:
            godaddy_nameservers = godaddy_client.get_nameservers(domain_config['domain_name'])
        except Exception as e:
            errors.append(f"GoDaddy: {str(e)}")
        
        try:
            aws_nameservers = aws_client.get_nameservers(domain_config['domain_name'])
        except Exception as e:
            errors.append(f"AWS: {str(e)}")
        
        domain_config['godaddy_nameservers'] = godaddy_nameservers
        domain_config['aws_nameservers'] = aws_nameservers
        domain_config['last_check'] = datetime.now().isoformat()
        
        if errors:
            domain_config['error_message'] = '; '.join(errors)
            domain_config['is_compliant'] = False
        else:
            domain_config['error_message'] = None
            godaddy_ns_set = set([ns.lower().rstrip('.') for ns in godaddy_nameservers])
            aws_ns_set = set([ns.lower().rstrip('.') for ns in aws_nameservers])
            domain_config['is_compliant'] = godaddy_ns_set == aws_ns_set
        
        return domain_config
    except Exception as e:
        domain_config['error_message'] = f"Check failed: {str(e)}"
        domain_config['is_compliant'] = False
        domain_config['last_check'] = datetime.now().isoformat()
        return domain_config


def background_checker():
    """Background thread to check domain compliance at configured intervals"""
    global checker_running, domains_storage
    
    while checker_running:
        try:
            current_time = time.time()
            
            for domain_id, domain_config in list(domains_storage.items()):
                last_check_time = domain_config.get('last_check_timestamp', 0)
                interval = domain_config.get('check_interval', 300)
                
                if current_time - last_check_time >= interval:
                    print(f"[Background Check] Checking domain: {domain_config['domain_name']}")
                    domain_config['last_check_timestamp'] = current_time
                    domains_storage[domain_id] = check_domain_compliance(domain_config)
            
            time.sleep(10)
        except Exception as e:
            print(f"[Background Checker Error] {str(e)}")
            time.sleep(10)


@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', username=session['username'])


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        # If already logged in, redirect to index
        if 'username' in session:
            return redirect(url_for('index'))
        return render_template('login.html')
    
    # POST request - handle login
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'status': 'error', 'message': 'Username and password are required'}), 400
    
    if username not in users_storage:
        return jsonify({'status': 'error', 'message': 'Invalid username or password'}), 401
    
    if users_storage[username]['password_hash'] != hash_password(password):
        return jsonify({'status': 'error', 'message': 'Invalid username or password'}), 401
    
    # Login successful
    session['username'] = username
    session.permanent = True
    
    return jsonify({
        'status': 'success',
        'message': 'Login successful',
        'username': username
    })


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        # If already logged in, redirect to index
        if 'username' in session:
            return redirect(url_for('index'))
        return render_template('register.html')
    
    # POST request - handle registration
    data = request.json
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    confirm_password = data.get('confirm_password', '')
    
    # Validation
    if not username or not email or not password or not confirm_password:
        return jsonify({'status': 'error', 'message': 'All fields are required'}), 400
    
    if len(username) < 3:
        return jsonify({'status': 'error', 'message': 'Username must be at least 3 characters'}), 400
    
    if len(password) < 6:
        return jsonify({'status': 'error', 'message': 'Password must be at least 6 characters'}), 400
    
    if password != confirm_password:
        return jsonify({'status': 'error', 'message': 'Passwords do not match'}), 400
    
    if username in users_storage:
        return jsonify({'status': 'error', 'message': 'Username already exists'}), 400
    
    # Check if email already exists
    for user_data in users_storage.values():
        if user_data['email'] == email:
            return jsonify({'status': 'error', 'message': 'Email already registered'}), 400
    
    # Create user
    users_storage[username] = {
        'password_hash': hash_password(password),
        'email': email,
        'created_at': datetime.now().isoformat()
    }
    
    # Auto-login after registration
    session['username'] = username
    session.permanent = True
    
    return jsonify({
        'status': 'success',
        'message': 'Registration successful',
        'username': username
    })


@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'status': 'success', 'message': 'Logged out successfully'})


@app.route('/check-nameservers', methods=['POST'])
@login_required
def check_nameservers():
    """
    Check and compare nameservers between GoDaddy and AWS Route53
    
    Expected JSON payload:
    {
        "godaddy_api_key": "key:secret or just combined key",
        "aws_access_key": "AWS Access Key ID",
        "aws_secret_key": "AWS Secret Access Key",
        "domain_name": "example.com"
    }
    """
    try:
        data = request.json
        godaddy_api_key = data.get('godaddy_api_key')
        godaddy_api_secret = data.get('godaddy_api_secret')
        aws_access_key = data.get('aws_access_key')
        aws_secret_key = data.get('aws_secret_key')
        domain_name = data.get('domain_name')

        # Validate required fields
        if not all([godaddy_api_key, godaddy_api_secret, aws_access_key, aws_secret_key, domain_name]):
            return jsonify({
                'status': 'error',
                'message': 'All fields are required!'
            }), 400

        # Clean up domain name (remove whitespace)
        domain_name = domain_name.strip()

        # Initialize API clients
        try:
            godaddy_client = GoDaddy(godaddy_api_key, godaddy_api_secret)
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'GoDaddy initialization error: {str(e)}'
            }), 400

        try:
            aws_client = Aws(aws_access_key, aws_secret_key)
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'AWS initialization error: {str(e)}'
            }), 400

        # Fetch nameservers from both providers
        godaddy_nameservers = []
        aws_nameservers = []
        errors = []

        # Get GoDaddy nameservers
        try:
            godaddy_nameservers = godaddy_client.get_nameservers(domain_name)
        except Exception as e:
            errors.append(f"GoDaddy: {str(e)}")

        # Get AWS nameservers
        try:
            aws_nameservers = aws_client.get_nameservers(domain_name)
        except Exception as e:
            errors.append(f"AWS: {str(e)}")

        # If both failed, return error
        if not godaddy_nameservers and not aws_nameservers:
            return jsonify({
                'status': 'error',
                'message': 'Failed to fetch nameservers from both providers. ' + '; '.join(errors)
            }), 500

        # If one failed, return partial error
        if errors:
            return jsonify({
                'status': 'partial_error',
                'message': '; '.join(errors),
                'domain': domain_name,
                'godaddy_nameservers': godaddy_nameservers,
                'aws_nameservers': aws_nameservers,
                'is_compliant': False
            }), 200

        # Normalize nameservers for comparison (lowercase, remove trailing dots)
        godaddy_ns_set = set([ns.lower().rstrip('.') for ns in godaddy_nameservers])
        aws_ns_set = set([ns.lower().rstrip('.') for ns in aws_nameservers])

        is_compliant = godaddy_ns_set == aws_ns_set

        return jsonify({
            'status': 'success',
            'domain': domain_name,
            'godaddy_nameservers': sorted(list(godaddy_ns_set)),
            'aws_nameservers': sorted(list(aws_ns_set)),
            'is_compliant': is_compliant,
            'message': 'Nameservers match! 🎉' if is_compliant else 'Nameservers do NOT match! ⚠️'
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Unexpected error: {str(e)}'
        }), 500


@app.route('/domains', methods=['GET'])
@login_required
def get_domains():
    """Get all monitored domains for the current user"""
    username = session['username']
    domains_list = []
    
    for domain_id, domain_config in domains_storage.items():
        # Only return domains belonging to the current user
        if domain_config.get('owner') != username:
            continue
        
        # Don't send credentials to frontend
        safe_config = {
            'id': domain_config['id'],
            'domain_name': domain_config['domain_name'],
            'check_interval': domain_config['check_interval'],
            'is_compliant': domain_config['is_compliant'],
            'last_check': domain_config.get('last_check'),
            'godaddy_nameservers': domain_config.get('godaddy_nameservers', []),
            'aws_nameservers': domain_config.get('aws_nameservers', []),
            'error_message': domain_config.get('error_message'),
            'added_at': domain_config.get('added_at')
        }
        domains_list.append(safe_config)
    
    return jsonify({
        'status': 'success',
        'domains': domains_list
    })


@app.route('/domains', methods=['POST'])
@login_required
def add_domain():
    """Add a new domain for monitoring"""
    global checker_running, checker_thread, domains_storage
    
    username = session['username']
    
    try:
        data = request.json
        godaddy_api_key = data.get('godaddy_api_key')
        godaddy_api_secret = data.get('godaddy_api_secret')
        aws_access_key = data.get('aws_access_key')
        aws_secret_key = data.get('aws_secret_key')
        domain_name = data.get('domain_name', '').strip()
        check_interval = data.get('check_interval', 300)  # default 5 minutes
        
        # Validate required fields
        if not all([godaddy_api_key, godaddy_api_secret, aws_access_key, aws_secret_key, domain_name]):
            return jsonify({
                'status': 'error',
                'message': 'All fields are required!'
            }), 400
        
        # Check if domain already exists for this user
        for domain_config in domains_storage.values():
            if (domain_config['domain_name'].lower() == domain_name.lower() and 
                domain_config.get('owner') == username):
                return jsonify({
                    'status': 'error',
                    'message': f'Domain {domain_name} is already being monitored!'
                }), 400
        
        # Create domain configuration
        domain_id = str(uuid.uuid4())
        domain_config = {
            'id': domain_id,
            'owner': username,  # Add owner field
            'domain_name': domain_name,
            'godaddy_api_key': godaddy_api_key,
            'godaddy_api_secret': godaddy_api_secret,
            'aws_access_key': aws_access_key,
            'aws_secret_key': aws_secret_key,
            'check_interval': int(check_interval),
            'is_compliant': None,
            'last_check': None,
            'last_check_timestamp': 0,
            'godaddy_nameservers': [],
            'aws_nameservers': [],
            'error_message': None,
            'added_at': datetime.now().isoformat()
        }
        
        # Perform initial check
        domain_config = check_domain_compliance(domain_config)
        domain_config['last_check_timestamp'] = time.time()
        
        # Store domain
        domains_storage[domain_id] = domain_config
        
        # Start background checker if not running
        if not checker_running:
            checker_running = True
            checker_thread = threading.Thread(target=background_checker, daemon=True)
            checker_thread.start()
            print("[Background Checker] Started")
        
        # Return safe config
        safe_config = {
            'id': domain_config['id'],
            'domain_name': domain_config['domain_name'],
            'check_interval': domain_config['check_interval'],
            'is_compliant': domain_config['is_compliant'],
            'last_check': domain_config.get('last_check'),
            'godaddy_nameservers': domain_config.get('godaddy_nameservers', []),
            'aws_nameservers': domain_config.get('aws_nameservers', []),
            'error_message': domain_config.get('error_message'),
            'added_at': domain_config.get('added_at')
        }
        
        return jsonify({
            'status': 'success',
            'message': f'Domain {domain_name} added successfully!',
            'domain': safe_config
        })
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to add domain: {str(e)}'
        }), 500


@app.route('/domains/<domain_id>', methods=['DELETE'])
@login_required
def delete_domain(domain_id):
    """Remove a domain from monitoring"""
    username = session['username']
    
    if domain_id in domains_storage and domains_storage[domain_id].get('owner') == username:
        domain_name = domains_storage[domain_id]['domain_name']
        del domains_storage[domain_id]
        return jsonify({
            'status': 'success',
            'message': f'Domain {domain_name} removed from monitoring'
        })
    else:
        return jsonify({
            'status': 'error',
            'message': 'Domain not found'
        }), 404


@app.route('/domains/<domain_id>/check', methods=['POST'])
@login_required
def check_domain_now(domain_id):
    """Manually trigger a check for a specific domain"""
    global domains_storage
    username = session['username']
    
    if domain_id not in domains_storage or domains_storage[domain_id].get('owner') != username:
        return jsonify({
            'status': 'error',
            'message': 'Domain not found'
        }), 404
    
    try:
        domain_config = domains_storage[domain_id]
        domain_config = check_domain_compliance(domain_config)
        domain_config['last_check_timestamp'] = time.time()
        domains_storage[domain_id] = domain_config
        
        # Return safe config
        safe_config = {
            'id': domain_config['id'],
            'domain_name': domain_config['domain_name'],
            'check_interval': domain_config['check_interval'],
            'is_compliant': domain_config['is_compliant'],
            'last_check': domain_config.get('last_check'),
            'godaddy_nameservers': domain_config.get('godaddy_nameservers', []),
            'aws_nameservers': domain_config.get('aws_nameservers', []),
            'error_message': domain_config.get('error_message'),
            'added_at': domain_config.get('added_at')
        }
        
        return jsonify({
            'status': 'success',
            'domain': safe_config
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Check failed: {str(e)}'
        }), 500


@app.route('/domains/<domain_id>/interval', methods=['PUT'])
@login_required
def update_check_interval(domain_id):
    """Update the check interval for a domain"""
    global domains_storage
    username = session['username']
    
    if domain_id not in domains_storage or domains_storage[domain_id].get('owner') != username:
        return jsonify({
            'status': 'error',
            'message': 'Domain not found'
        }), 404
    
    try:
        data = request.json
        check_interval = int(data.get('check_interval', 300))
        
        if check_interval < 60:
            return jsonify({
                'status': 'error',
                'message': 'Check interval must be at least 60 seconds'
            }), 400
        
        domains_storage[domain_id]['check_interval'] = check_interval
        
        return jsonify({
            'status': 'success',
            'message': f'Check interval updated to {check_interval} seconds'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to update interval: {str(e)}'
        }), 500


if __name__ == '__main__':
    # Run on 0.0.0.0 to make it accessible from Docker
    app.run(host='0.0.0.0', debug=True, port=5000)

