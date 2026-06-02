"""Sample PRS markdown fixture for testing."""

# Document Title: PRS Security Requirements

<<<PAGE:1>>>

# Chapter 1: Access Control

This chapter defines requirements for controlling access to systems.

## Section 1.1: Authentication

Users shall be authenticated using multi-factor authentication. At least two factors must be used. Sessions shall timeout after 30 minutes of inactivity.

## Section 1.2: Authorization

All users shall be assigned roles with minimal required privileges. Role-based access control must be implemented. Quarterly access reviews are mandatory.

<<<PAGE:2>>>

# Chapter 2: Data Protection

Data protection requirements govern encryption and secure handling.

## Section 2.1: Encryption at Rest

All sensitive data shall be encrypted using AES-256. Encryption keys must be stored securely. Key rotation shall occur annually.

## Section 2.2: Encryption in Transit

Communication channels shall use TLS 1.3 or higher. Certificate pinning is recommended. Cipher suites must follow NIST recommendations.

<<<PAGE:3>>>

# Chapter 3: Logging and Monitoring

## Section 3.1: Audit Logging

All security-relevant events shall be logged. Logs must include timestamp, user, action, and result. Logs shall be retained for at least 90 days.

## Section 3.2: Monitoring

Real-time monitoring of security events is required. Alerts must be triggered for unauthorized access attempts. Dashboard must display system status.
