# Contributing to ShadowGuard

Thank you for your interest in contributing to ShadowGuard, the Enterprise AI Security Platform. This document provides guidelines and information for contributors.

## Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct. We are committed to providing a welcoming and inclusive environment for all contributors.

## Getting Started

### Development Environment Setup

Before contributing, set up your development environment following the instructions in the DEPLOYMENT_GUIDE.md file. Ensure you have:

- Python 3.11 or higher
- Node.js 18 or higher
- Git for version control
- A code editor with Python and JavaScript support

### Project Structure

Understanding the project structure will help you navigate and contribute effectively:

```
shadowguard/
├── shadowguard-backend/          # Flask backend application
│   ├── src/
│   │   ├── models/              # Database models
│   │   ├── routes/              # API endpoints
│   │   ├── services/            # Business logic and external integrations
│   │   └── main.py              # Application entry point
│   ├── requirements.txt         # Python dependencies
│   └── venv/                    # Virtual environment
├── shadowguard-frontend/         # React frontend application
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── hooks/               # Custom React hooks
│   │   └── lib/                 # Utility functions
│   ├── package.json             # Node.js dependencies
│   └── dist/                    # Built frontend files
├── docs/                        # Documentation
├── LICENSE                      # Apache 2.0 license
└── README.md                    # Project overview
```

## How to Contribute

### Reporting Issues

When reporting issues, please provide:

1. **Clear Description**: Describe the issue clearly and concisely
2. **Steps to Reproduce**: Provide detailed steps to reproduce the problem
3. **Expected Behavior**: Describe what you expected to happen
4. **Actual Behavior**: Describe what actually happened
5. **Environment Information**: Include OS, Python version, browser, etc.
6. **Screenshots**: If applicable, include screenshots or error messages

### Suggesting Features

For feature requests, please provide:

1. **Use Case**: Explain the problem the feature would solve
2. **Proposed Solution**: Describe your proposed solution
3. **Alternatives**: Mention any alternative solutions you've considered
4. **Additional Context**: Provide any additional context or examples

### Code Contributions

#### Before You Start

1. **Check Existing Issues**: Look for existing issues or feature requests
2. **Discuss Large Changes**: For significant changes, create an issue first to discuss the approach
3. **Fork the Repository**: Create a fork of the repository to work on

#### Development Workflow

1. **Create a Branch**: Create a feature branch from the main branch
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**: Implement your changes following the coding standards
3. **Test Your Changes**: Ensure all tests pass and add new tests if needed
4. **Commit Your Changes**: Use clear, descriptive commit messages
   ```bash
   git commit -m "feat: add user authentication middleware"
   ```

5. **Push Your Branch**: Push your branch to your fork
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create Pull Request**: Submit a pull request with a clear description

#### Pull Request Guidelines

Your pull request should include:

1. **Clear Title**: Use a descriptive title that summarizes the changes
2. **Detailed Description**: Explain what changes were made and why
3. **Testing Information**: Describe how the changes were tested
4. **Documentation Updates**: Update documentation if needed
5. **Breaking Changes**: Clearly note any breaking changes

## Coding Standards

### Python (Backend)

Follow these Python coding standards:

**Code Style**
- Use PEP 8 style guide
- Maximum line length of 88 characters (Black formatter standard)
- Use meaningful variable and function names
- Include docstrings for all public functions and classes

**Example:**
```python
def create_payment_session(payment_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a payment session with the configured payment gateway.
    
    Args:
        payment_data: Dictionary containing payment information
        
    Returns:
        Dictionary containing session information or error details
    """
    # Implementation here
    pass
```

**Security Considerations**
- Never commit sensitive information (API keys, passwords)
- Use environment variables for configuration
- Validate all input data
- Implement proper error handling without exposing sensitive information

### JavaScript/React (Frontend)

Follow these JavaScript and React standards:

**Code Style**
- Use ESLint and Prettier for consistent formatting
- Use meaningful component and variable names
- Prefer functional components with hooks
- Use TypeScript for type safety where possible

**Example:**
```jsx
const PaymentForm = ({ onSubmit, loading }) => {
  const [formData, setFormData] = useState({
    amount: '',
    currency: 'GBP'
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <form onSubmit={handleSubmit}>
      {/* Form implementation */}
    </form>
  );
};
```

**Component Guidelines**
- Keep components small and focused
- Use proper prop validation
- Implement proper error boundaries
- Follow accessibility best practices

### Database

When working with database models:

**Model Design**
- Use descriptive table and column names
- Include proper constraints and indexes
- Add timestamps for audit trails
- Use appropriate data types

**Migrations**
- Create migration scripts for schema changes
- Test migrations on sample data
- Document any data transformation requirements

## Testing

### Backend Testing

Write tests for backend functionality:

```python
def test_create_payment_session():
    """Test payment session creation with valid data."""
    payment_data = {
        'user_id': 1,
        'amount': 10.00,
        'currency': 'GBP'
    }
    
    result = create_payment_session(payment_data)
    
    assert result['success'] is True
    assert 'session_id' in result
```

### Frontend Testing

Write tests for React components:

```jsx
import { render, screen, fireEvent } from '@testing-library/react';
import PaymentForm from './PaymentForm';

test('renders payment form correctly', () => {
  render(<PaymentForm onSubmit={jest.fn()} />);
  
  expect(screen.getByLabelText(/amount/i)).toBeInTheDocument();
  expect(screen.getByRole('button', { name: /submit/i })).toBeInTheDocument();
});
```

### Running Tests

Execute tests before submitting contributions:

```bash
# Backend tests
cd shadowguard-backend
python -m pytest

# Frontend tests
cd shadowguard-frontend
npm test
```

## Security Guidelines

Security is paramount in ShadowGuard. Follow these security guidelines:

### General Security Practices

1. **Input Validation**: Always validate and sanitize user input
2. **Authentication**: Implement proper authentication and authorization
3. **Encryption**: Use encryption for sensitive data storage and transmission
4. **Logging**: Log security events without exposing sensitive information
5. **Dependencies**: Keep dependencies updated and scan for vulnerabilities

### Payment Security

When working with payment functionality:

1. **PCI Compliance**: Follow PCI DSS guidelines
2. **Data Minimization**: Store only necessary payment information
3. **Secure Transmission**: Use HTTPS for all payment communications
4. **Webhook Verification**: Always verify webhook signatures
5. **Error Handling**: Handle payment errors securely

### Code Review Security

During code reviews, check for:

1. **Injection Vulnerabilities**: SQL injection, XSS, command injection
2. **Authentication Bypass**: Proper access controls
3. **Information Disclosure**: Sensitive data in logs or responses
4. **Cryptographic Issues**: Proper use of encryption and hashing
5. **Business Logic Flaws**: Proper validation of business rules

## Documentation

### Code Documentation

Document your code effectively:

1. **Inline Comments**: Explain complex logic and business rules
2. **Function Documentation**: Use docstrings for all public functions
3. **API Documentation**: Document API endpoints with examples
4. **Configuration Documentation**: Document configuration options

### User Documentation

Update user-facing documentation when needed:

1. **README Updates**: Keep the README current with new features
2. **Deployment Guide**: Update deployment instructions for new requirements
3. **API Documentation**: Update API documentation for new endpoints
4. **Security Documentation**: Document security features and best practices

## License and Copyright

### License Agreement

By contributing to ShadowGuard, you agree that your contributions will be licensed under the Apache License 2.0. This ensures that the project remains open source while allowing for commercial use.

### Copyright Headers

Include the appropriate copyright header in new files:

```python
# Copyright 2024 B.M.
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
```

### Contributor License Agreement

For significant contributions, you may be asked to sign a Contributor License Agreement (CLA) to ensure that the project can continue to be distributed under the Apache License 2.0.

## Community and Communication

### Getting Help

If you need help while contributing:

1. **Documentation**: Check existing documentation first
2. **Issues**: Search existing issues for similar problems
3. **Discussions**: Use GitHub Discussions for questions and ideas
4. **Code Review**: Ask for feedback during the pull request process

### Community Guidelines

When participating in the community:

1. **Be Respectful**: Treat all community members with respect
2. **Be Constructive**: Provide constructive feedback and suggestions
3. **Be Patient**: Remember that everyone is learning and contributing voluntarily
4. **Be Inclusive**: Welcome newcomers and help them get started

## Recognition

Contributors to ShadowGuard are recognized in several ways:

1. **Contributors List**: Active contributors are listed in the project README
2. **Release Notes**: Significant contributions are mentioned in release notes
3. **Community Recognition**: Outstanding contributions may be highlighted in community communications

## Questions?

If you have questions about contributing that aren't covered in this guide, please:

1. Check the existing documentation
2. Search for existing issues or discussions
3. Create a new issue with the "question" label
4. Reach out to the maintainers

Thank you for contributing to ShadowGuard and helping to make AI security more accessible and effective for organizations worldwide!

