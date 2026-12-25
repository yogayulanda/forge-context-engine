# V1 Encoding and Sanitization

Source: OWASP ASVS 5.0.0, levels 1 and 2. License: CC BY-SA 4.0. Requirement text is unchanged.

## V1.1 Encoding and Sanitization Architecture

- **V1.1.1** (L2) Verify that input is decoded or unescaped into a canonical form only once, it is only decoded when encoded data in that form is expected, and that this is done before processing the input further, for example it is not performed after input validation or sanitization.
- **V1.1.2** (L2) Verify that the application performs output encoding and escaping either as a final step before being used by the interpreter for which it is intended or by the interpreter itself.

## V1.2 Injection Prevention

- **V1.2.1** (L1) Verify that output encoding for an HTTP response, HTML document, or XML document is relevant for the context required, such as encoding the relevant characters for HTML elements, HTML attributes, HTML comments, CSS, or HTTP header fields, to avoid changing the message or document structure.
- **V1.2.2** (L1) Verify that when dynamically building URLs, untrusted data is encoded according to its context (e.g., URL encoding or base64url encoding for query or path parameters). Ensure that only safe URL protocols are permitted (e.g., disallow javascript: or data:).
- **V1.2.3** (L1) Verify that output encoding or escaping is used when dynamically building JavaScript content (including JSON), to avoid changing the message or document structure (to avoid JavaScript and JSON injection).
- **V1.2.4** (L1) Verify that data selection or database queries (e.g., SQL, HQL, NoSQL, Cypher) use parameterized queries, ORMs, entity frameworks, or are otherwise protected from SQL Injection and other database injection attacks. This is also relevant when writing stored procedures.
- **V1.2.5** (L1) Verify that the application protects against OS command injection and that operating system calls use parameterized OS queries or use contextual command line output encoding.
- **V1.2.6** (L2) Verify that the application protects against LDAP injection vulnerabilities, or that specific security controls to prevent LDAP injection have been implemented.
- **V1.2.7** (L2) Verify that the application is protected against XPath injection attacks by using query parameterization or precompiled queries.
- **V1.2.8** (L2) Verify that LaTeX processors are configured securely (such as not using the "--shell-escape" flag) and an allowlist of commands is used to prevent LaTeX injection attacks.
- **V1.2.9** (L2) Verify that the application escapes special characters in regular expressions (typically using a backslash) to prevent them from being misinterpreted as metacharacters.

## V1.3 Sanitization

- **V1.3.1** (L1) Verify that all untrusted HTML input from WYSIWYG editors or similar is sanitized using a well-known and secure HTML sanitization library or framework feature.
- **V1.3.2** (L1) Verify that the application avoids the use of eval() or other dynamic code execution features such as Spring Expression Language (SpEL). Where there is no alternative, any user input being included must be sanitized before being executed.
- **V1.3.3** (L2) Verify that data being passed to a potentially dangerous context is sanitized beforehand to enforce safety measures, such as only allowing characters which are safe for this context and trimming input which is too long.
- **V1.3.4** (L2) Verify that user-supplied Scalable Vector Graphics (SVG) scriptable content is validated or sanitized to contain only tags and attributes (such as draw graphics) that are safe for the application, e.g., do not contain scripts and foreignObject.
- **V1.3.5** (L2) Verify that the application sanitizes or disables user-supplied scriptable or expression template language content, such as Markdown, CSS or XSL stylesheets, BBCode, or similar.
- **V1.3.6** (L2) Verify that the application protects against Server-side Request Forgery (SSRF) attacks, by validating untrusted data against an allowlist of protocols, domains, paths and ports and sanitizing potentially dangerous characters before using the data to call another service.
- **V1.3.7** (L2) Verify that the application protects against template injection attacks by not allowing templates to be built based on untrusted input. Where there is no alternative, any untrusted input being included dynamically during template creation must be sanitized or strictly validated.
- **V1.3.8** (L2) Verify that the application appropriately sanitizes untrusted input before use in Java Naming and Directory Interface (JNDI) queries and that JNDI is configured securely to prevent JNDI injection attacks.
- **V1.3.9** (L2) Verify that the application sanitizes content before it is sent to memcache to prevent injection attacks.
- **V1.3.10** (L2) Verify that format strings which might resolve in an unexpected or malicious way when used are sanitized before being processed.
- **V1.3.11** (L2) Verify that the application sanitizes user input before passing to mail systems to protect against SMTP or IMAP injection.

## V1.4 Memory, String, and Unmanaged Code

- **V1.4.1** (L2) Verify that the application uses memory-safe string, safer memory copy and pointer arithmetic to detect or prevent stack, buffer, or heap overflows.
- **V1.4.2** (L2) Verify that sign, range, and input validation techniques are used to prevent integer overflows.
- **V1.4.3** (L2) Verify that dynamically allocated memory and resources are released, and that references or pointers to freed memory are removed or set to null to prevent dangling pointers and use-after-free vulnerabilities.

## V1.5 Safe Deserialization

- **V1.5.1** (L1) Verify that the application configures XML parsers to use a restrictive configuration and that unsafe features such as resolving external entities are disabled to prevent XML eXternal Entity (XXE) attacks.
- **V1.5.2** (L2) Verify that deserialization of untrusted data enforces safe input handling, such as using an allowlist of object types or restricting client-defined object types, to prevent deserialization attacks. Deserialization mechanisms that are explicitly defined as insecure must not be used with untrusted input.
