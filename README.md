# ShadowGuard - Enterprise AI Security Platform

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python](https://img.shields.io/badge/Python-3.11+-green.svg)](https://python.org)
[![React](https://img.shields.io/badge/React-18+-blue.svg)](https://reactjs.org)
[![Security](https://img.shields.io/badge/Security-Enterprise%20Grade-red.svg)](https://github.com/your-org/shadowguard)

ShadowGuard is a comprehensive enterprise AI security platform designed to protect organizations against the dangers of shadow AI usage while enabling secure and compliant AI adoption. The platform provides real-time monitoring, policy enforcement, and risk management for AI tool interactions across your organization.

## 🚀 Key Features

### AI Security & Monitoring
- **Real-time AI Tool Monitoring**: Track and monitor interactions with popular AI platforms (ChatGPT, Claude, Gemini, etc.)
- **Shadow AI Detection**: Identify unauthorized AI usage and potential security risks
- **Data Classification**: Automatically classify and protect sensitive data in AI interactions
- **Risk Assessment**: Advanced risk scoring and threat detection algorithms

### Policy Management
- **Flexible Policy Engine**: Create and manage custom AI usage policies
- **Compliance Frameworks**: Built-in support for GDPR, HIPAA, SOX, and other regulations
- **Automated Enforcement**: Real-time policy enforcement with blocking, redaction, and alerting
- **Audit Trail**: Comprehensive logging and reporting for compliance requirements

### Enterprise Integration
- **Multi-tenant Architecture**: Support for multiple organizations and departments
- **SSO Integration**: Seamless integration with existing identity providers
- **API-first Design**: Comprehensive REST API for custom integrations
- **Scalable Infrastructure**: Designed for enterprise-scale deployments

### Payment & Subscription Management
- **Flexible Pricing Tiers**: Freemium, Essential, Professional, and Enterprise plans
- **Secure Payment Processing**: Integrated with Skrill and other payment gateways
- **Subscription Management**: Automated billing and subscription lifecycle management
- **Usage Analytics**: Detailed usage tracking and reporting

## 🏗️ Architecture

ShadowGuard follows a modern, secure architecture pattern:

- **Frontend**: React-based dashboard with responsive design and real-time updates
- **Backend**: Flask-based REST API with comprehensive security controls
- **Database**: SQLAlchemy ORM with support for SQLite, PostgreSQL, and MySQL
- **Payment Processing**: Secure integration with Skrill payment gateway
- **Security**: End-to-end encryption, secure authentication, and comprehensive audit logging

## 📋 Prerequisites

- **Python 3.11+** with pip and virtual environment support
- **Node.js 18+** with npm or pnpm package manager
- **Database**: SQLite (default) or PostgreSQL for production
- **Payment Gateway**: Skrill merchant account for payment processing
- **SSL Certificate**: Required for production HTTPS deployment

## 🚀 Quick Start

### Development Environment

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd shadowguard
   ```

2. **Setup Backend**
   ```bash
   cd shadowguard-backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Setup Frontend**
   ```bash
   cd shadowguard-frontend
   pnpm install
   ```

4. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start Development Servers**
   ```bash
   # Terminal 1 - Backend
   cd shadowguard-backend
   source venv/bin/activate
   python src/main.py

   # Terminal 2 - Frontend
   cd shadowguard-frontend
   pnpm run dev --host
   ```

6. **Access the Application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:5000/api

## 🔧 Configuration

### Environment Variables

Configure the application using environment variables in your `.env` file:

```env
# Flask Configuration
SECRET_KEY=your-secure-secret-key
FLASK_ENV=development

# Skrill Payment Configuration
SKRILL_MERCHANT_EMAIL=your-merchant@example.com
SKRILL_API_PASSWORD=your-api-password
SKRILL_SECRET_WORD=your-secret-word

# Security Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
JWT_SECRET_KEY=your-jwt-secret-key
```

See `.env.example` for a complete list of configuration options.

### Payment Gateway Setup

1. **Create Skrill Merchant Account**
   - Sign up at https://www.skrill.com/en/business/
   - Complete merchant verification process
   - Obtain API credentials

2. **Configure Webhook URLs**
   - Set status URL to: `https://your-domain.com/api/webhooks/skrill`
   - Configure return and cancel URLs as needed

3. **Test Integration**
   - Use Skrill sandbox environment for testing
   - Verify webhook signature validation
   - Test payment flows end-to-end

## 📚 API Documentation

### Authentication Endpoints
```
POST /api/users                    # Create user account
GET  /api/users                    # List users
GET  /api/users/{id}               # Get user details
PUT  /api/users/{id}               # Update user
```

### Policy Management
```
GET  /api/policies                 # List policies
POST /api/policies                 # Create policy
GET  /api/policies/{id}            # Get policy details
PUT  /api/policies/{id}            # Update policy
```

### Payment Processing
```
GET  /api/plans                    # Get pricing plans
POST /api/payment/create-session   # Create payment session
GET  /api/payment/status/{id}      # Get payment status
POST /api/payment/refund           # Initiate refund
```

### Subscription Management
```
GET  /api/subscriptions            # List subscriptions
POST /api/subscriptions            # Create subscription
PUT  /api/subscriptions/{id}       # Update subscription
POST /api/subscriptions/{id}/cancel # Cancel subscription
```

## 🔒 Security Features

### Data Protection
- **Encryption at Rest**: Sensitive data encrypted in database
- **Encryption in Transit**: All communications secured with HTTPS
- **Field-level Encryption**: Critical fields encrypted with AES-256
- **Secure Key Management**: Environment-based key management

### Access Control
- **Authentication**: Secure user authentication with session management
- **Authorization**: Role-based access control (RBAC)
- **API Security**: Rate limiting, input validation, and CORS protection
- **Audit Logging**: Comprehensive security event logging

### Compliance
- **GDPR Ready**: Data subject rights and privacy controls
- **SOC 2 Type II**: Security and availability controls
- **ISO 27001**: Information security management alignment
- **PCI DSS**: Payment card industry compliance

## 🚀 Deployment

### Production Deployment

For production deployment, follow the comprehensive deployment guide:

1. **Server Setup**: Configure production server with security hardening
2. **SSL Configuration**: Install and configure SSL certificates
3. **Database Setup**: Configure PostgreSQL for production use
4. **Process Management**: Set up systemd services for automatic startup
5. **Monitoring**: Implement logging, monitoring, and alerting
6. **Backup Strategy**: Configure automated backups and recovery

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions.

### Docker Deployment

Deploy using Docker for containerized environments:

```bash
# Build and run with Docker Compose
docker-compose up -d

# Scale services as needed
docker-compose up -d --scale shadowguard=3
```

## 📊 Pricing Plans

| Plan | Monthly | Features |
|------|---------|----------|
| **Freemium** | £0 | Basic monitoring, 5 users, community support |
| **Essential** | £2 | Advanced monitoring, 25 users, email support |
| **Professional** | £3.50 | Full features, 100 users, priority support |
| **Enterprise** | £5 | Unlimited users, custom integrations, dedicated support |

*Annual billing available with significant discounts*

## 🤝 Contributing

We welcome contributions from the community! Please read our [Contributing Guide](CONTRIBUTING.md) for details on:

- Code of conduct and community guidelines
- Development environment setup
- Coding standards and best practices
- Testing requirements and procedures
- Security considerations for contributors
- Pull request process and review guidelines

### Development Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request
5. Participate in code review

## 📄 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

### Dual Licensing

ShadowGuard operates under a dual licensing model:
- **Apache 2.0**: Core platform features for community use
- **Commercial License**: Advanced features and enterprise support

## 🆘 Support

### Community Support
- **Documentation**: Comprehensive guides and API documentation
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: Community questions and discussions

### Enterprise Support
- **Priority Support**: Dedicated support channels for enterprise customers
- **Professional Services**: Implementation and customization services
- **Training**: On-site and remote training programs
- **SLA**: Service level agreements for enterprise deployments

### Getting Help

1. **Check Documentation**: Review existing documentation and guides
2. **Search Issues**: Look for existing issues or solutions
3. **Create Issue**: Submit detailed bug reports or feature requests
4. **Community Discussion**: Ask questions in GitHub Discussions

## 🗺️ Roadmap

### Current Version (v1.0)
- ✅ Core AI monitoring and policy management
- ✅ Skrill payment integration
- ✅ Basic security controls and audit logging
- ✅ React dashboard and REST API

### Upcoming Features (v1.1)
- 🔄 Advanced threat detection with ML
- 🔄 Additional payment gateway integrations
- 🔄 Enhanced compliance reporting
- 🔄 Mobile application support

### Future Releases
- 📋 Zero-trust architecture implementation
- 📋 Advanced analytics and reporting
- 📋 Third-party security tool integrations
- 📋 Multi-cloud deployment support

## 🏢 About

ShadowGuard is developed by B.M. and the open-source community. Our mission is to make AI security accessible and effective for organizations of all sizes.

### Contact Information
- **Website**: https://shadowguard.ai
- **Email**: support@shadowguard.ai
- **Security**: security@shadowguard.ai

---

**Protect your organization against shadow AI. Deploy ShadowGuard today.**

