import os
import re

# Paths
BASE_DIR = r"c:\Wemp\nginx\html\port-ecom"
TEMP_DUMP = os.path.join(BASE_DIR, "config", "temp_dump.sql")
SCHEMA_FILE = os.path.join(BASE_DIR, "config", "schema.sql")

def clean_sql_dump():
    print(f"Cleaning SQL dump from {TEMP_DUMP} to {SCHEMA_FILE}...")
    try:
        with open(TEMP_DUMP, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        with open(SCHEMA_FILE, 'w', encoding='utf-8') as f:
            for line in lines:
                # Skip CREATE DATABASE and USE statements
                if line.strip().upper().startswith("CREATE DATABASE") or \
                   line.strip().upper().startswith("USE "):
                    continue
                f.write(line)
        print("SQL dump cleaned.")
    except Exception as e:
        print(f"Error cleaning SQL dump: {e}")

def remove_comments(content, file_ext):
    if file_ext in ['.php', '.js', '.css']:
        # Remove single line comments // ... (be careful with URLs http://...)
        # Regex to match // but not inside quotes or after http:
        # This is tricky with simple regex, but for standard code comments:
        # 1. Block comments /* ... */
        pattern_block = r'/\*[\s\S]*?\*/'
        content = re.sub(pattern_block, '', content)
        
        # 2. Single line comments // ...
        # simplified: match // followed by anything until newline
        # But protect URLs: http:// https://
        # We can try to match // that is NOT preceded by :
        pattern_line = r'(?<!:)\/\/.*'
        # This might update code like $var = "//string"; so it's risky.
        # However, typically comments are distinct.
        # A safer approach for this task given "remove comments from all files":
        # We will attempt to use a more robust regex or just strip obvious ones.
        
        # Let's use a slightly safer regex that handles strings roughly
        # Or just standard Pattern for C-style comments
        
        def replacer(match):
            s = match.group(0)
            if s.startswith('/'):
                return " " # replace comment with space
            else:
                return s # return string literal/regex literal as is

        pattern = r'//.*?$|/\*.*?\*/|\'(?:\\.|[^\\\'])*\'|"(?:\\.|[^\\"])*"'
        # For PHP/JS/CSS.
        # CSS only has /* */.
        # JS/PHP have // and /* */.
        
        if file_ext == '.css':
            content = re.sub(r'/\*[\s\S]*?\*/', '', content)
        else:
            # PHP/JS
            # We need to handle regex literals in JS too, but that's hard.
            # We will use the pattern above which handles strings.
            # Flags: MULTILINE (for $) and DOTALL (for .) checks not needed often if we handle \n manually
            
            # Re-compile with MULTILINE for $ to match end of line
            regex = re.compile(pattern, re.DOTALL | re.MULTILINE)
            content = regex.sub(replacer, content)
            
        # Remove HTML comments <!-- --> if any
        content = re.sub(r'<!--[\s\S]*?-->', '', content)
        
        # Remove empty lines created by comment removal
        # content = re.sub(r'^\s*$\n', '', content, flags=re.MULTILINE)
        
        return content
    return content

def process_files():
    print("Removing comments from files...")
    extensions = ['.php', '.js', '.css', '.html']
    count = 0
    for root, dirs, files in os.walk(BASE_DIR):
        if '.git' in dirs:
            dirs.remove('.git')
        
        for file in files:
            ext = os.path.splitext(file)[1]
            if ext in extensions:
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    new_content = remove_comments(content, ext)
                    
                    if new_content != content:
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        count += 1
                except Exception as e:
                    print(f"Error processing {file_path}: {e}")
    print(f"Processed {count} files.")

if __name__ == "__main__":
    clean_sql_dump()
    process_files()
