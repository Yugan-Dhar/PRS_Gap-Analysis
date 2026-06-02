<<<PAGE:18>>>
Chapter 2: Common Security Requirements
Section 2.1: Access and Authorization

2.1.1 Authentication for Product Management and Maintenance interfaces

Requirement:

IP Router shall support mutual authentication of entities on management interfaces.
Secure cryptographic controls prescribed in Table 1 of the latest document "Indian
Telecommunication Security Assurance Requirements (ITSAR) for Cryptographic Controls"
shall only be used for IP Router management and maintenance.

[Ref: TEC 64498:2024/TSDSI STD T1.3GPP 33.117 17.2.0 V1.2.0 Section 4.2.3.4.4.1]

2.1.2 Management Traffic Protection

Requirement:

IP Router management traffic shall be protected strictly using secure cryptographic controls.

[Ref: TEC 64498:2024/TSDSI STD T1.3GPP 33.117 17.2.0 V1.2.0 Section 4.2.3.2.4]
<<<PAGE:19>>>
2.1.3 Role-Based access control policy

Requirement:

The IP Router shall support Role Based Access Control (RBAC). The RBAC system shall control
how users interact with resources and which operations they can perform.

[Ref: TSDSI STD T1.3GPP 33.117-17.2.0 V.1.0.0. Section 4.2.3.4.6.2]

Section 2.2: Authentication Attribute Management

2.2.1 Authentication Policy

Requirement:

The usage of a system function without successful authentication shall be prevented.

[Ref: TSDSI STD T1.3GPP 33.117-17.2.0 V.1.0.0. Section 4.2.3.4.1.1]
<<<PAGE:55>>>
Chapter 3: Specific Security Requirements
Section 3.2: API Related

3.2.4 Access Token shall be signed

Requirement:

Access tokens shall be signed using approved secure cryptographic controls.
This requirement applies to API-based authentication and authorization flows.

[Ref: https://example.org/itsar/api-access-token-signing]
