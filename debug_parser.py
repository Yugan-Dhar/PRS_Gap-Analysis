import re

markdown = '# Authentication\n\n## Multi-Factor Authentication\n\nThe system shall support MFA with at least two factors.\n\n## Password Policy\n\nPasswords shall be at least 12 characters long.'

heading_pattern = re.compile(r'^(#{1,6})\s+(.+?)$', re.MULTILINE)
matches = list(heading_pattern.finditer(markdown))

for idx, match in enumerate(matches):
    level = len(match.group(1))
    title = match.group(2).strip()
    
    body_start = match.end()
    body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(markdown)
    body = markdown[body_start:body_end].strip()
    
    print(f"Level {level}: '{title}'")
    print(f"  Body: '{body[:60]}...'")
    print(f"  Has body: {bool(body)}")
    print()
