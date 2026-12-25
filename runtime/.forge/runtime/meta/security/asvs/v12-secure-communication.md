# V12 Secure Communication

Source: OWASP ASVS 5.0.0, levels 1 and 2. License: CC BY-SA 4.0. Requirement text is unchanged.

## V12.1 General TLS Security Guidance

- **V12.1.1** (L1) Verify that only the latest recommended versions of the TLS protocol are enabled, such as TLS 1.2 and TLS 1.3. The latest version of the TLS protocol must be the preferred option.
- **V12.1.2** (L2) Verify that only recommended cipher suites are enabled, with the strongest cipher suites set as preferred. L3 applications must only support cipher suites which provide forward secrecy.
- **V12.1.3** (L2) Verify that the application validates that mTLS client certificates are trusted before using the certificate identity for authentication or authorization.

## V12.2 HTTPS Communication with External Facing Services

- **V12.2.1** (L1) Verify that TLS is used for all connectivity between a client and external facing, HTTP-based services, and does not fall back to insecure or unencrypted communications.
- **V12.2.2** (L1) Verify that external facing services use publicly trusted TLS certificates.

## V12.3 General Service to Service Communication Security

- **V12.3.1** (L2) Verify that an encrypted protocol such as TLS is used for all inbound and outbound connections to and from the application, including monitoring systems, management tools, remote access and SSH, middleware, databases, mainframes, partner systems, or external APIs. The server must not fall back to insecure or unencrypted protocols.
- **V12.3.2** (L2) Verify that TLS clients validate certificates received before communicating with a TLS server.
- **V12.3.3** (L2) Verify that TLS or another appropriate transport encryption mechanism used for all connectivity between internal, HTTP-based services within the application, and does not fall back to insecure or unencrypted communications.
- **V12.3.4** (L2) Verify that TLS connections between internal services use trusted certificates. Where internally generated or self-signed certificates are used, the consuming service must be configured to only trust specific internal CAs and specific self-signed certificates.
