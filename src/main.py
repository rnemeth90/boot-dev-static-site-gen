from textnode import TextNode, TextType
import shutil
import os
import sys
from util import markdown_to_html_node

def copy_files(source, destination):
    shutil.copytree(source, destination, dirs_exist_ok=True)

def extract_title(markdown):
    # It should pull the h1 header from the markdown file (the line that starts with a single #) and return it.
    # If there is no h1 header, raise an exception.
    # extract_title("# Hello") should return "Hello" (strip the # and any leading or trailing whitespace)

    lines = markdown.splitlines()
    for line in lines:
        if line.startswith("# "):
            return line[2:].strip()
    raise ValueError("No h1 header found in the markdown.")

def generate_page(from_path, template_path, dest_path, basepath="/"):
    print(f"Generating page from {from_path} using template {template_path} to {dest_path}")
    
    from_markdown = open(from_path, 'r').read()
    template = open(template_path, 'r').read()

    from_node = markdown_to_html_node(from_markdown)
    html = from_node.to_html()
    title = extract_title(from_markdown)
    template = template.replace("{{ Title }}", title)
    template = template.replace("{{ Content }}", html)
    
    # Replace href="/ with href="{basepath} and src="/ with src="{basepath}
    template = template.replace('href="/', f'href="{basepath}')
    template = template.replace('src="/', f'src="{basepath}')

    # Create destination directory if it doesn't exist
    dest_dir = os.path.dirname(dest_path)
    if dest_dir:
        os.makedirs(dest_dir, exist_ok=True)

    with open(dest_path, 'w') as f:
        f.write(template)
    print(f"Page generated at {dest_path}")

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath="/"):
    # Crawl every entry in the content directory
    for root, dirs, files in os.walk(dir_path_content):
        # For each markdown file found, generate a new .html file using the same template.html. The generated pages should be written to the docs directory in the same directory structure.
        for file in files:
            if file.endswith(".md"):
                # Get the full path to the source markdown file
                source_path = os.path.join(root, file)
                
                # Calculate the relative path from the content directory
                rel_path = os.path.relpath(source_path, dir_path_content)
                
                # Replace .md with .html and construct destination path
                rel_path_html = os.path.splitext(rel_path)[0] + ".html"
                dest_path = os.path.join(dest_dir_path, rel_path_html)
                
                # Generate the page
                generate_page(source_path, template_path, dest_path, basepath)



def main():
    # Get basepath from CLI argument, default to "/"
    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
    
    # Ensure basepath ends with / unless it's just "/"
    if basepath != "/" and not basepath.endswith("/"):
        basepath = basepath + "/"
    
    copy_files("./static/", "./docs/")
    generate_pages_recursive("./content", "./template.html", "./docs", basepath)

if __name__ == "__main__":
    main()
