# NS Checker - Nameserver Compliance Tool

A modern, Gen-Z styled web application for verifying nameserver compliance between GoDaddy and AWS Route53.

![NS Checker](https://img.shields.io/badge/Status-Production%20Ready-success)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Flask](https://img.shields.io/badge/Flask-Latest-green)

---

## 🎯 What is NS Checker?

NS Checker is a full-stack web application that helps you ensure your domain's nameservers are properly synchronized between **GoDaddy** (domain registrar) and **AWS Route53** (DNS hosting). 

### Key Features

- ✅ **Real-time NS Verification**: Check nameserver compliance with a single click
- 🔐 **Secure Credential Handling**: All API keys are password-protected in the UI
- 🎨 **Modern UI**: Beautiful Gen-Z styled interface with smooth animations
- 💬 **Built-in Help Chatbot**: Get answers to common questions instantly
- 🚀 **Fast & Reliable**: Built with Flask and optimized for performance
- 🐳 **Docker Ready**: Easy deployment with Docker containers

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- GoDaddy API Key ([Get it here](https://developer.godaddy.com/keys))
- AWS Access Key with Route53 permissions ([How to create](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html))

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Kailash
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   - Open your browser and navigate to: `http://localhost:5000`

### Using Docker

1. **Build and run with Docker Compose**
   ```bash
   ./docker-compose-run.sh
   ```

2. **Or use the individual scripts**
   ```bash
   # Build the image
   ./docker-build.sh
   
   # Run the container
   ./docker-run.sh
   ```

---

## 📖 How to Use

1. **Enter Your Credentials**
   - GoDaddy API Key (format: `key:secret`)
   - AWS Access Key ID
   - AWS Secret Access Key
   - Domain name to check (e.g., `example.com`)

2. **Click "Check Nameservers"**
   - The tool will fetch nameservers from both providers
   - Compare them automatically
   - Show you the results

3. **Review Results**
   - ✅ **Compliant**: Nameservers match perfectly
   - ⚠️ **Non-Compliant**: Nameservers don't match (update required)

---

## 🔐 Security & Privacy

- **Password-Protected Fields**: All API keys and credentials are hidden in the UI (`type="password"`)
- **No Data Storage**: Credentials are never stored on the server
- **Secure Communication**: All API calls use HTTPS
- **Client-Side Only**: Credentials are only sent during the check request

---

## 📚 Documentation

Comprehensive documentation is available in the `docs/` folder:

- **[README.md](docs/README.md)** - Complete overview and getting started guide
- **[QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md)** - Quick reference for common tasks
- **[NS_CHECK_IMPLEMENTATION.md](docs/NS_CHECK_IMPLEMENTATION.md)** - Technical implementation details
- **[VISUAL_OVERVIEW.md](docs/VISUAL_OVERVIEW.md)** - Visual diagrams and architecture
- **[UPDATE_SUMMARY.md](docs/UPDATE_SUMMARY.md)** - Recent changes and updates
- **[CHATBOT_COMPLETE.md](docs/CHATBOT_COMPLETE.md)** - Chatbot implementation guide
- **[DOCKER.md](docs/DOCKER.md)** - Docker deployment guide

---

## 🛠️ Project Structure

```
Kailash/
├── app.py                      # Flask backend application
├── Aws.py                      # AWS Route53 integration
├── GoDaddy.py                  # GoDaddy API integration
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose configuration
├── test_ns_check.py           # Test suite
├── templates/
│   └── index.html             # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css         # Stylesheet
│   └── js/
│       └── script.js         # Frontend JavaScript
└── docs/                      # Documentation folder
    ├── README.md
    ├── QUICK_REFERENCE.md
    └── ... (other docs)
```

---

## 🧪 Testing

Run the test suite to verify everything is working:

```bash
python test_ns_check.py
```

Expected output:
```
🧪 NS Check Test Suite
============================================================
✓ GoDaddy client initialized successfully
✓ AWS client initialized successfully
✓ Nameserver comparison logic validated
✓ Sample JSON responses loaded
============================================================
```

---

## 🎨 UI Features

### Modern Design
- **Animated starry background** ✨
- **Gradient text effects** 🌈
- **Smooth transitions** 💫
- **Responsive design** 📱

### Chatbot Assistant 💬
Built-in chatbot that helps with:
- How to use the tool
- Getting GoDaddy API keys
- Getting AWS credentials
- Understanding NS compliance
- Troubleshooting tips

---

## 🔧 API Endpoints

### `POST /check-nameservers`

Check nameserver compliance between GoDaddy and AWS.

**Request Body:**
```json
{
  "godaddy_api_key": "your_key:your_secret",
  "aws_access_key": "AKIAXXXXXXXX",
  "aws_secret_key": "your_secret_key",
  "domain_name": "example.com"
}
```

**Success Response:**
```json
{
  "status": "success",
  "domain": "example.com",
  "godaddy_nameservers": ["ns1.example.com", "ns2.example.com"],
  "aws_nameservers": ["ns1.example.com", "ns2.example.com"],
  "is_compliant": true,
  "message": "Nameservers match! 🎉"
}
```

**Non-Compliant Response:**
```json
{
  "status": "success",
  "domain": "example.com",
  "godaddy_nameservers": ["ns1.godaddy.com"],
  "aws_nameservers": ["ns1.aws.com"],
  "is_compliant": false,
  "message": "Nameservers do NOT match! ⚠️"
}
```

---

## 🐛 Troubleshooting

### Common Issues

**"Domain not found in Route53"**
- Ensure the domain exists as a Hosted Zone in Route53
- Verify you're using the correct AWS account

**"GoDaddy API Error"**
- Check that you've entered the complete API key (format: `key:secret`)
- Ensure you're using Production keys for live domains
- Verify the domain is in your GoDaddy account

**"Nameservers don't match"**
- This is expected if nameservers aren't synchronized
- Update nameservers in GoDaddy to match AWS Route53
- DNS propagation can take 24-48 hours

For more help, check the **[QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md)** or use the built-in chatbot.

---

## 🤝 Contributing

Contributions are welcome! Please read the documentation in the `docs/` folder before contributing.

---

## 📝 License

This project is provided as-is for domain management purposes.

---

## 🙏 Credits

Built with:
- **Flask** - Python web framework
- **Boto3** - AWS SDK for Python
- **Requests** - HTTP library
- **Docker** - Containerization

---

## 📞 Support

For issues or questions:
1. Check the [QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md) for common solutions
2. Review the [NS_CHECK_IMPLEMENTATION.md](docs/NS_CHECK_IMPLEMENTATION.md) for technical details
3. Use the built-in chatbot for quick help
4. Run the test suite: `python test_ns_check.py`

---

**Made with 💜 for checking those NS records**

