"""
Enhanced utility to remove duplicate locators from both .properties and .json files.
Handles:
- .properties files (key=value format)
- .json files (JSON locator definitions)
"""

import json
import re
import sys
from collections import OrderedDict
from pathlib import Path
import argparse


def parse_json_file(file_path):
    """Parse a JSON locator file and return structured data."""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    entries = []
    if isinstance(data, dict):
        for key, value in data.items():
            # Handle nested structures
            if isinstance(value, dict) and 'locator' in value:
                xpath = value['locator']
            elif isinstance(value, str):
                xpath = value
            else:
                xpath = str(value)
            
            entries.append({
                'key': key,
                'value': xpath,
                'original': value
            })
    
    return entries


def remove_duplicates_json(entries, verbose=False):
    """Remove duplicate entries from parsed JSON locators."""
    seen_keys = OrderedDict()
    seen_values = OrderedDict()
    duplicates_removed = {'exact': [], 'value': []}
    
    cleaned_data = {}
    
    for entry in entries:
        key = entry['key']
        value = entry['value']
        
        if key in seen_keys:
            duplicates_removed['exact'].append({
                'key': key,
                'value': value,
                'first_occurrence': seen_keys[key]
            })
            if verbose:
                print(f"  [DUPLICATE KEY] {key}={value}")
            continue
        
        if value in seen_values:
            duplicates_removed['value'].append({
                'key': key,
                'value': value,
                'first_occurrence': seen_values[value]
            })
            if verbose:
                print(f"  [DUPLICATE VALUE] {key}={value}")
                print(f"    Same as '{seen_values[value]['key']}'")
            continue
        
        seen_keys[key] = {'key': key, 'value': value}
        seen_values[value] = {'key': key, 'value': value}
        cleaned_data[key] = entry['original']
    
    return cleaned_data, duplicates_removed


def process_json_file(input_path, output_path=None, verbose=False):
    """Process a single JSON locator file."""
    input_path = Path(input_path)
    
    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_cleaned{input_path.suffix}"
    else:
        output_path = Path(output_path)
    
    print(f"\nProcessing JSON: {input_path}")
    
    # Parse the file
    entries = parse_json_file(input_path)
    print(f"Total locators in file: {len(entries)}")
    
    # Remove duplicates
    if verbose:
        print("\nAnalyzing duplicates...")
    cleaned_data, duplicates_removed = remove_duplicates_json(entries, verbose)
    
    # Write cleaned file
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(cleaned_data, f, indent=2, ensure_ascii=False)
    
    return duplicates_removed


def process_directory_enhanced(directory_path, pattern="*locators*", verbose=False):
    """Process all locator files (both .properties and .json) in a directory."""
    directory = Path(directory_path)
    
    if not directory.exists() or not directory.is_dir():
        print(f"Error: Directory not found: {directory}")
        return
    
    # Find both properties and json files
    prop_files = list(directory.glob("**/*.properties"))
    json_files = list(directory.glob("**/*.json"))
    
    all_files = prop_files + json_files
    
    if not all_files:
        print(f"No locator files found in {directory}")
        return
    
    print(f"\nFound {len(all_files)} locator file(s):")
    print(f"  - .properties files: {len(prop_files)}")
    print(f"  - .json files: {len(json_files)}")
    
    total_duplicates = {'exact': 0, 'value': 0}
    
    for file_path in all_files:
        print(f"\n{'='*70}")
        if file_path.suffix == '.json':
            duplicates = process_json_file(file_path, verbose=verbose)
            total_duplicates['exact'] += len(duplicates['exact'])
            total_duplicates['value'] += len(duplicates['value'])
        else:
            # Use the original properties processing
            from remove_duplicates import process_file
            process_file(file_path, verbose=verbose)
    
    print(f"\n{'='*70}")
    print(f"OVERALL SUMMARY")
    print(f"{'='*70}")
    print(f"Files processed: {len(all_files)}")
    print(f"Total duplicates removed: {total_duplicates['exact'] + total_duplicates['value']}")
    print(f"{'='*70}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Remove duplicate locators from .properties and .json files'
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('-f', '--file', help='Process a single file')
    group.add_argument('-d', '--directory', help='Process all files in a directory')
    
    parser.add_argument('-o', '--output', help='Output file path')
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Print detailed information')
    
    args = parser.parse_args()
    
    if args.file:
        file_path = Path(args.file)
        if file_path.suffix == '.json':
            process_json_file(file_path, args.output, args.verbose)
        else:
            from remove_duplicates import process_file
            process_file(file_path, args.output, args.verbose)
    elif args.directory:
        process_directory_enhanced(args.directory, verbose=args.verbose)


if __name__ == '__main__':
    main()
