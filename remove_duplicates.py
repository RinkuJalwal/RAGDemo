#!/usr/bin/env python
"""
Utility to remove duplicate locators from .properties files.
This script identifies and removes:
1. Exact duplicate entries (same key and value)
2. Duplicate values (different keys but same locator xpath)

Usage:
    python remove_duplicates.py -f MPRBuilderLocators.properties
"""

import re
import sys
from collections import OrderedDict
from pathlib import Path
import argparse


def parse_properties_file(file_path):
    """Parse a .properties file and return structured data."""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    entries = []
    for line_num, line in enumerate(lines, 1):
        stripped = line.strip()
        
        # Keep comments and empty lines as-is
        if not stripped or stripped.startswith('#'):
            entries.append({
                'type': 'comment',
                'line_num': line_num,
                'original': line,
                'key': None,
                'value': None
            })
        else:
            # Try to parse as key=value
            match = re.match(r'^([^=]+)=(.*)$', stripped)
            if match:
                key = match.group(1).strip()
                value = match.group(2).strip()
                entries.append({
                    'type': 'property',
                    'line_num': line_num,
                    'original': line,
                    'key': key,
                    'value': value
                })
            else:
                # Keep unparseable lines
                entries.append({
                    'type': 'other',
                    'line_num': line_num,
                    'original': line,
                    'key': None,
                    'value': None
                })
    
    return entries


def remove_duplicates(entries, verbose=False):
    """Remove duplicate entries from parsed properties."""
    seen_keys = OrderedDict()  # Track first occurrence of each key
    seen_values = OrderedDict()  # Track first occurrence of each value
    duplicates_removed = {
        'exact': [],  # Same key
        'value': []   # Different key, same value
    }
    
    cleaned_entries = []
    
    for entry in entries:
        if entry['type'] != 'property':
            cleaned_entries.append(entry)
            continue
        
        key = entry['key']
        value = entry['value']
        
        # Check for exact duplicate (same key)
        if key in seen_keys:
            duplicates_removed['exact'].append({
                'key': key,
                'value': value,
                'line_num': entry['line_num'],
                'first_occurrence': seen_keys[key]
            })
            if verbose:
                print(f"  [DUPLICATE KEY] Line {entry['line_num']}: {key}={value}")
                print(f"    First seen at line {seen_keys[key]['line_num']}")
            continue
        
        # Check for duplicate value (different key, same xpath)
        if value in seen_values:
            duplicates_removed['value'].append({
                'key': key,
                'value': value,
                'line_num': entry['line_num'],
                'first_occurrence': seen_values[value]
            })
            if verbose:
                print(f"  [DUPLICATE VALUE] Line {entry['line_num']}: {key}={value}")
                print(f"    Same value as '{seen_values[value]['key']}' at line {seen_values[value]['line_num']}")
            continue
        
        # Not a duplicate, keep it
        seen_keys[key] = {'line_num': entry['line_num'], 'value': value}
        seen_values[value] = {'line_num': entry['line_num'], 'key': key}
        cleaned_entries.append(entry)
    
    return cleaned_entries, duplicates_removed


def write_properties_file(entries, output_path):
    """Write cleaned entries back to file."""
    with open(output_path, 'w', encoding='utf-8') as f:
        for entry in entries:
            f.write(entry['original'])


def print_summary(duplicates_removed):
    """Print summary of removed duplicates."""
    exact_count = len(duplicates_removed['exact'])
    value_count = len(duplicates_removed['value'])
    total = exact_count + value_count
    
    print(f"\n{'='*70}")
    print(f"SUMMARY OF DUPLICATES REMOVED")
    print(f"{'='*70}")
    print(f"Exact duplicates (same key):           {exact_count}")
    print(f"Value duplicates (different key):      {value_count}")
    print(f"Total duplicates removed:              {total}")
    print(f"{'='*70}\n")


def process_file(input_path, output_path=None, verbose=False):
    """Process a single properties file."""
    input_path = Path(input_path)
    
    if not input_path.exists():
        print(f"Error: File not found: {input_path}")
        return
    
    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_cleaned{input_path.suffix}"
    else:
        output_path = Path(output_path)
    
    print(f"\nProcessing: {input_path}")
    print(f"Output will be saved to: {output_path}")
    
    # Parse the file
    entries = parse_properties_file(input_path)
    print(f"Total lines in file: {len(entries)}")
    
    # Remove duplicates
    if verbose:
        print("\nAnalyzing duplicates...")
    cleaned_entries, duplicates_removed = remove_duplicates(entries, verbose)
    
    # Write cleaned file
    write_properties_file(cleaned_entries, output_path)
    
    # Print summary
    print_summary(duplicates_removed)
    print(f"Cleaned file saved to: {output_path}")
    
    # Save duplicate report
    report_path = output_path.parent / f"{output_path.stem}_duplicates_report.txt"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("DUPLICATE LOCATORS REPORT\n")
        f.write("=" * 70 + "\n\n")
        
        f.write(f"Exact Duplicates (Same Key) - {len(duplicates_removed['exact'])} found:\n")
        f.write("-" * 70 + "\n")
        for dup in duplicates_removed['exact']:
            f.write(f"Line {dup['line_num']}: {dup['key']}={dup['value']}\n")
            f.write(f"  First occurrence at line {dup['first_occurrence']['line_num']}\n\n")
        
        f.write("\n" + "=" * 70 + "\n")
        f.write(f"Value Duplicates (Different Keys, Same Value) - {len(duplicates_removed['value'])} found:\n")
        f.write("-" * 70 + "\n")
        for dup in duplicates_removed['value']:
            f.write(f"Line {dup['line_num']}: {dup['key']}={dup['value']}\n")
            f.write(f"  Same value as '{dup['first_occurrence']['key']}' at line {dup['first_occurrence']['line_num']}\n\n")
    
    print(f"Detailed report saved to: {report_path}")


def process_directory(directory_path, pattern="*.properties", verbose=False):
    """Process all .properties files in a directory."""
    directory = Path(directory_path)
    
    if not directory.exists() or not directory.is_dir():
        print(f"Error: Directory not found or invalid: {directory}")
        return
    
    files = list(directory.glob(pattern))
    
    if not files:
        print(f"No files matching pattern '{pattern}' found in {directory}")
        return
    
    print(f"\nFound {len(files)} file(s) to process:")
    for f in files:
        print(f"  - {f.name}")
    
    for file_path in files:
        process_file(file_path, verbose=verbose)
        print("\n" + "="*70 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Remove duplicate locators from .properties files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Process single file
  python remove_duplicates.py -f MPRBuilderLocators.properties
  
  # Process single file with verbose output
  python remove_duplicates.py -f MPRBuilderLocators.properties -v
  
  # Process all .properties files in a directory
  python remove_duplicates.py -d ./data/website_docs
  
  # Process specific pattern in directory
  python remove_duplicates.py -d ./data/website_docs -p "*Locators.properties"
  
  # Specify custom output file
  python remove_duplicates.py -f input.properties -o output.properties
        '''
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('-f', '--file', help='Process a single .properties file')
    group.add_argument('-d', '--directory', help='Process all .properties files in a directory')
    
    parser.add_argument('-o', '--output', help='Output file path (for single file mode)')
    parser.add_argument('-p', '--pattern', default='*.properties', 
                       help='File pattern to match (for directory mode, default: *.properties)')
    parser.add_argument('-v', '--verbose', action='store_true', 
                       help='Print detailed information about each duplicate')
    
    args = parser.parse_args()
    
    if args.file:
        process_file(args.file, args.output, args.verbose)
    elif args.directory:
        process_directory(args.directory, args.pattern, args.verbose)


if __name__ == '__main__':
    main()
