"""
Script to split MPRBuilderLocators.properties into page-wise JSON files
"""
import json
import re
from pathlib import Path
from collections import defaultdict

def parse_properties_file(file_path):
    """Parse the properties file and group locators by section."""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    sections = defaultdict(lambda: {
        'locators': {},
        'description': '',
        'keywords': []
    })
    
    current_section = 'general'
    current_description = []
    
    for line in lines:
        line = line.rstrip()
        
        # Skip empty lines
        if not line.strip():
            continue
        
        # Check for section headers (comments with === or multiple #)
        if line.strip().startswith('#'):
            # Extract section name from comment
            section_match = re.search(r'#{2,}\s*([A-Z\s]+(?:PAGE|SECTION|LOCATORS)?)\s*#{0,}', line, re.IGNORECASE)
            if section_match:
                section_name = section_match.group(1).strip()
                # Clean up section name
                section_name = re.sub(r'\s+', '_', section_name.lower())
                section_name = re.sub(r'[^\w-]', '', section_name)
                if section_name:
                    current_section = section_name
                    current_description = []
            else:
                # Regular comment - add to description
                comment_text = line.lstrip('#').strip()
                if comment_text and not comment_text.startswith('=') and not comment_text.startswith('-'):
                    current_description.append(comment_text)
            continue
        
        # Parse locator line (key=value)
        match = re.match(r'^([a-zA-Z_0-9]+)=(.*)$', line)
        if match:
            key = match.group(1)
            value = match.group(2)
            
            # Store in current section
            sections[current_section]['locators'][key] = value
            
            # Add description if we have accumulated comments
            if current_description and not sections[current_section]['description']:
                sections[current_section]['description'] = ' '.join(current_description[:3])
                current_description = []
    
    return sections

def categorize_locators(sections):
    """Organize sections into meaningful page categories."""
    page_categories = {}
    
    # Define page mappings based on common patterns
    page_mapping = {
        'landing_page': ['landing', 'lp', 'home'],
        'payment': ['payment', 'credit_card', 'checkout'],
        'select_country': ['country', 'location'],
        'choose_template': ['template', 'choose_template', 'skin'],
        'personal_info': ['personal', 'contact', 'heading'],
        'work_history': ['work', 'experience', 'job', 'employer', 'wh_'],
        'education': ['education', 'school', 'degree', 'edu_'],
        'skills': ['skill', 'skills_'],
        'summary': ['summary', 'professional_summary'],
        'finalize': ['finalize', 'preview', 'download'],
        'dashboard': ['dashboard', 'my_account'],
        'language': ['language', 'lang'],
        'certifications': ['certification', 'cert'],
        'additional': ['additional', 'accomplishment', 'affiliation', 'website'],
        'authentication': ['signin', 'login', 'register', 'member'],
        'enhance_ai': ['enhance', 'ai_'],
        'mobile': ['ebmobile', 'mobile_']
    }
    
    for section_name, section_data in sections.items():
        # Determine which category this section belongs to
        category = 'miscellaneous'
        
        section_lower = section_name.lower()
        for cat, keywords in page_mapping.items():
            if any(keyword in section_lower for keyword in keywords):
                category = cat
                break
        
        # Check locator keys for additional context
        if category == 'miscellaneous' and section_data['locators']:
            locator_keys = ' '.join(section_data['locators'].keys()).lower()
            for cat, keywords in page_mapping.items():
                if any(keyword in locator_keys for keyword in keywords):
                    category = cat
                    break
        
        # Add to category
        if category not in page_categories:
            page_categories[category] = {
                'page_name': category.replace('_', ' ').title(),
                'sections': [],
                'locators': {},
                'description': '',
                'keywords': set()
            }
        
        # Merge locators
        page_categories[category]['locators'].update(section_data['locators'])
        page_categories[category]['sections'].append(section_name)
        
        # Add keywords from section name
        keywords = section_name.replace('_', ' ').split()
        page_categories[category]['keywords'].update(keywords)
        
        # Use first meaningful description
        if section_data['description'] and not page_categories[category]['description']:
            page_categories[category]['description'] = section_data['description']
    
    return page_categories

def create_json_structure(page_data):
    """Create JSON structure matching existing format."""
    # Extract URL pattern from locators if possible
    url_pattern = '/resume/' + page_data['page_name'].lower().replace(' ', '-')
    
    # Categorize locators by type
    buttons = {}
    fields = {}
    links = {}
    other = {}
    
    for key, value in page_data['locators'].items():
        key_lower = key.lower()
        
        if any(btn in key_lower for btn in ['btn', 'button', 'cta', 'continue', 'next', 'back', 'submit']):
            buttons[key] = value
        elif any(fld in key_lower for fld in ['input', 'textbox', 'field', 'placeholder', 'dropdown', 'select']):
            fields[key] = value
        elif any(lnk in key_lower for lnk in ['link', 'href', 'anchor']):
            links[key] = value
        else:
            other[key] = value
    
    json_structure = {
        'page_name': page_data['page_name'],
        'url': url_pattern,
        'description': page_data['description'] or f"Locators for {page_data['page_name']}",
        'keywords': sorted(list(page_data['keywords'])),
        'sections': page_data['sections']
    }
    
    if buttons:
        json_structure['buttons'] = buttons
    if fields:
        json_structure['fields'] = fields
    if links:
        json_structure['links'] = links
    if other:
        json_structure['locators'] = other
    
    return json_structure

def split_properties_to_json(input_file, output_dir):
    """Main function to split properties file into JSON files."""
    input_path = Path(input_file)
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    print(f"Reading {input_path}...")
    sections = parse_properties_file(input_path)
    print(f"Found {len(sections)} sections")
    
    print("Categorizing locators...")
    page_categories = categorize_locators(sections)
    print(f"Organized into {len(page_categories)} page categories")
    
    # Create JSON files
    created_files = []
    for category, page_data in page_categories.items():
        json_structure = create_json_structure(page_data)
        
        # Create filename
        filename = f"{category}-locators.json"
        filepath = output_path / filename
        
        # Write JSON file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(json_structure, f, indent=2, ensure_ascii=False)
        
        created_files.append((filename, len(page_data['locators'])))
        print(f"  ✓ Created {filename} ({len(page_data['locators'])} locators)")
    
    # Create summary report
    report_path = output_path / "split_summary.txt"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("Locator Files Split Summary\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total files created: {len(created_files)}\n\n")
        
        total_locators = sum(count for _, count in created_files)
        f.write(f"Total locators: {total_locators}\n\n")
        
        f.write("Files:\n")
        for filename, count in sorted(created_files, key=lambda x: x[1], reverse=True):
            f.write(f"  - {filename}: {count} locators\n")
    
    print(f"\n✓ Successfully created {len(created_files)} JSON files")
    print(f"✓ Total locators: {sum(count for _, count in created_files)}")
    print(f"✓ Summary saved to: {report_path}")
    
    return created_files

if __name__ == "__main__":
    input_file = "data/website_docs/MPRBuilderLocators.properties"
    output_dir = "data/website_docs/mpr_locators"
    
    print("MPR Locators Split Tool")
    print("=" * 60)
    
    split_properties_to_json(input_file, output_dir)
    
    print("\n" + "=" * 60)
    print("Done! Check the 'mpr_locators' directory for JSON files.")
