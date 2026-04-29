import os
import glob

workspace_dir = "c:/Users/newch/Downloads/A20-App-090_Slack/A20-App-090-main/src"

files_to_check = glob.glob(f'{workspace_dir}/**/*.py', recursive=True) + \
                 glob.glob(f'{workspace_dir}/**/*.jsx', recursive=True) + \
                 glob.glob(f'{workspace_dir}/**/*.json', recursive=True)

count = 0
for file in files_to_check:
    try:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
        if 'company.com' in content:
            content = content.replace('company.com', 'gmail.com')
            with open(file, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            print(f"Updated {file}")
    except Exception as e:
        print(f"Error reading {file}: {e}")

print(f"Updated {count} files.")
