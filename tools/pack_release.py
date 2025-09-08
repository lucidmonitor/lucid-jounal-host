#!/usr/bin/env python3
"""
Build and Release Automation Script
Scans workspace for projects, normalizes READMEs, builds projects, and creates release ZIPs.
"""

import os
import sys
import re
import json
import subprocess
import shutil
import zipfile
import hashlib
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import tempfile

class ReleaseBuilder:
    def __init__(self, workspace_root: str = "/app"):
        self.workspace_root = Path(workspace_root)
        self.release_dir = self.workspace_root / "release"
        self.release_dir.mkdir(exist_ok=True)
        
        # Patterns to identify personal names to remove
        self.personal_name_patterns = [
            re.compile(r'.*\barno\b.*', re.IGNORECASE),
            re.compile(r'.*\baichwalder\b.*', re.IGNORECASE),
        ]
        
        # Standard support section
        self.support_section = """---
## Support
Support: **Lucid Design Lab** — contact: **lucidmonitor@gmail.com**
---
"""

    def scan_projects(self) -> List[Path]:
        """Scan workspace for project directories."""
        projects = []
        
        # Check top-level and second-level directories
        for depth in [1, 2]:
            for item in self.workspace_root.rglob("*"):
                if item.is_dir() and item.relative_to(self.workspace_root).parts.__len__() <= depth:
                    # Skip system/hidden directories
                    if any(part.startswith('.') for part in item.parts):
                        continue
                    if item.name in ['node_modules', '__pycache__', '.pytest_cache', '.venv', 'release']:
                        continue
                        
                    # Check if it's a project directory
                    if self.is_project_directory(item):
                        projects.append(item)
        
        # Also check if root itself is a project
        if self.is_project_directory(self.workspace_root):
            projects.append(self.workspace_root)
            
        return list(set(projects))  # Remove duplicates

    def is_project_directory(self, path: Path) -> bool:
        """Check if directory contains project indicators."""
        indicators = [
            "build_windows.bat", "build.sh", "Makefile", 
            "pyproject.toml", "setup.py", "package.json", "requirements.txt"
        ]
        
        # Check for build scripts or package files
        for indicator in indicators:
            if (path / indicator).exists():
                return True
                
        # Check for src/ or app/ with README.md
        for subdir in ["src", "app"]:
            if (path / subdir).is_dir() and (path / "README.md").exists():
                return True
        
        # Check for Python projects with server.py or main.py
        if (path / "server.py").exists() or (path / "main.py").exists():
            return True
                
        return False

    def normalize_readme(self, readme_path: Path) -> None:
        """Normalize README.md by removing personal names and standardizing contact."""
        if not readme_path.exists():
            return
            
        try:
            with open(readme_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # Try with different encodings
            for encoding in ['latin-1', 'cp1252']:
                try:
                    with open(readme_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            else:
                print(f"Warning: Could not read {readme_path} with any encoding")
                return

        # Remove lines containing personal names
        lines = content.split('\n')
        filtered_lines = []
        
        for line in lines:
            should_remove = False
            for pattern in self.personal_name_patterns:
                if pattern.match(line.strip()):
                    should_remove = True
                    break
            if not should_remove:
                filtered_lines.append(line)

        # Remove existing support sections (case insensitive)
        content = '\n'.join(filtered_lines)
        content = re.sub(r'---\s*\n##\s*Support.*?---', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'##\s*Support.*?(\n##|\n$)', r'\1', content, flags=re.DOTALL | re.IGNORECASE)

        # Add standardized support section
        content = content.rstrip() + '\n\n' + self.support_section

        # Write back with UTF-8 encoding
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def get_project_version(self, project_path: Path) -> str:
        """Extract version from project files."""
        # Check package.json
        package_json = project_path / "package.json"
        if package_json.exists():
            try:
                with open(package_json, 'r') as f:
                    data = json.load(f)
                    if 'version' in data:
                        return data['version']
            except:
                pass

        # Check pyproject.toml
        pyproject = project_path / "pyproject.toml"
        if pyproject.exists():
            try:
                with open(pyproject, 'r') as f:
                    content = f.read()
                    match = re.search(r'version\s*=\s*["\']([^"\']+)["\']', content)
                    if match:
                        return match.group(1)
            except:
                pass

        # Check README.md for version
        readme = project_path / "README.md"
        if readme.exists():
            try:
                with open(readme, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Look for version patterns
                    patterns = [
                        r'[vV]ersion\s*[:\-]\s*([0-9]+\.[0-9]+(?:\.[0-9]+)?)',
                        r'[vV]([0-9]+\.[0-9]+(?:\.[0-9]+)?)',
                    ]
                    for pattern in patterns:
                        match = re.search(pattern, content)
                        if match:
                            return match.group(1)
            except:
                pass

        return "1.0"

    def build_project(self, project_path: Path) -> bool:
        """Build project if build script exists."""
        build_scripts = [
            ("build_windows.bat", "cmd /c"),
            ("build.sh", "bash"),
            ("Makefile", "make"),
        ]
        
        # Check for build scripts
        for script_name, command in build_scripts:
            script_path = project_path / script_name
            if script_path.exists():
                print(f"Building {project_path.name} using {script_name}")
                try:
                    if script_name == "build_windows.bat":
                        # For Windows batch files, we might need to handle them differently in Linux
                        print(f"Warning: Windows batch file found but running on Linux. Skipping build.")
                        return False
                    else:
                        result = subprocess.run(
                            f"{command} {script_path}",
                            shell=True,
                            cwd=project_path,
                            capture_output=True,
                            text=True,
                            timeout=300  # 5 minute timeout
                        )
                        if result.returncode == 0:
                            print(f"Build successful for {project_path.name}")
                            return True
                        else:
                            print(f"Build failed for {project_path.name}: {result.stderr}")
                            return False
                except subprocess.TimeoutExpired:
                    print(f"Build timeout for {project_path.name}")
                    return False
                except Exception as e:
                    print(f"Build error for {project_path.name}: {e}")
                    return False

        # Check for Node.js project
        package_json = project_path / "package.json"
        if package_json.exists():
            print(f"Building Node.js project {project_path.name}")
            try:
                # Install dependencies
                install_cmd = "yarn install" if (project_path / "yarn.lock").exists() else "npm ci"
                if not (project_path / "node_modules").exists():
                    result = subprocess.run(
                        install_cmd, shell=True, cwd=project_path,
                        capture_output=True, text=True, timeout=300
                    )
                    if result.returncode != 0:
                        print(f"Dependency installation failed: {result.stderr}")
                        return False

                # Build project
                build_cmd = "npm run build"
                result = subprocess.run(
                    build_cmd, shell=True, cwd=project_path,
                    capture_output=True, text=True, timeout=300
                )
                if result.returncode == 0:
                    print(f"Node.js build successful for {project_path.name}")
                    return True
                else:
                    print(f"Node.js build failed for {project_path.name}: {result.stderr}")
                    return False
            except subprocess.TimeoutExpired:
                print(f"Node.js build timeout for {project_path.name}")
                return False
            except Exception as e:
                print(f"Node.js build error for {project_path.name}: {e}")
                return False

        # Check for Python project with requirements.txt
        requirements_txt = project_path / "requirements.txt"
        if requirements_txt.exists():
            print(f"Building Python project {project_path.name}")
            try:
                # Install requirements if they exist
                result = subprocess.run(
                    f"pip install -r {requirements_txt}",
                    shell=True, cwd=project_path,
                    capture_output=True, text=True, timeout=300
                )
                if result.returncode == 0:
                    print(f"Requirements installed successfully for {project_path.name}")
                    return True
                else:
                    print(f"Requirements installation failed for {project_path.name}: {result.stderr}")
                    return False
            except subprocess.TimeoutExpired:
                print(f"Requirements installation timeout for {project_path.name}")
                return False
            except Exception as e:
                print(f"Requirements installation error for {project_path.name}: {e}")
                return False

        return False

    def create_zip(self, project_path: Path, version: str) -> Tuple[Path, int]:
        """Create ZIP file for project."""
        project_name = project_path.name if project_path != self.workspace_root else "workspace"
        zip_name = f"{project_name}_v{version}.zip"
        zip_path = self.release_dir / zip_name

        # Exclusion patterns
        exclude_patterns = [
            'node_modules', '.git', '.pytest_cache', '__pycache__', 
            '.venv', '*.log', 'release', '.emergent'
        ]

        print(f"Creating ZIP: {zip_name}")
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(project_path):
                # Filter out excluded directories
                dirs[:] = [d for d in dirs if not any(
                    d == pattern.strip('*') or d.startswith(pattern.strip('*'))
                    for pattern in exclude_patterns
                )]
                
                for file in files:
                    # Skip excluded files
                    if any(
                        file == pattern.strip('*') or 
                        file.endswith(pattern.strip('*')) or
                        pattern.strip('*') in file
                        for pattern in exclude_patterns
                    ):
                        continue
                        
                    file_path = Path(root) / file
                    arcname = file_path.relative_to(project_path)
                    zipf.write(file_path, arcname)

        zip_size = zip_path.stat().st_size
        return zip_path, zip_size

    def create_workspace_zip(self) -> Tuple[Path, int]:
        """Create comprehensive workspace ZIP with all projects."""
        zip_name = "Complete-Workspace_v1.0.zip"
        zip_path = self.release_dir / zip_name
        
        # Exclusion patterns for workspace ZIP
        exclude_patterns = [
            'node_modules', '.git', '.pytest_cache', '__pycache__', 
            '.venv', '*.log', 'release', '.emergent', 'build', 'dist'
        ]

        print(f"Creating comprehensive workspace ZIP: {zip_name}")
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(self.workspace_root):
                # Filter out excluded directories
                dirs[:] = [d for d in dirs if not any(
                    d == pattern.strip('*') or d.startswith(pattern.strip('*'))
                    for pattern in exclude_patterns
                )]
                
                for file in files:
                    # Skip excluded files
                    if any(
                        file == pattern.strip('*') or 
                        file.endswith(pattern.strip('*')) or
                        pattern.strip('*') in file
                        for pattern in exclude_patterns
                    ):
                        continue
                        
                    file_path = Path(root) / file
                    try:
                        arcname = file_path.relative_to(self.workspace_root)
                        zipf.write(file_path, arcname)
                    except ValueError:
                        # Skip files outside workspace root
                        continue

        zip_size = zip_path.stat().st_size
        return zip_path, zip_size

    def calculate_sha256(self, file_path: Path) -> str:
        """Calculate SHA256 hash of file."""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()

    def generate_checksums(self, zip_files: List[Tuple[Path, int]]) -> None:
        """Generate SHA256 checksums file."""
        checksums_path = self.release_dir / "CHECKSUMS.txt"
        
        with open(checksums_path, 'w') as f:
            f.write("# SHA256 Checksums for Release ZIPs\n")
            f.write("# Generated by Lucid Design Lab Build Automation\n\n")
            
            for zip_path, _ in zip_files:
                checksum = self.calculate_sha256(zip_path)
                f.write(f"{checksum}  {zip_path.name}\n")

    def generate_report(self, zip_files: List[Tuple[Path, int]], projects_info: List[Dict]) -> None:
        """Generate release report."""
        report_path = self.release_dir / "RELEASE_REPORT.md"
        
        with open(report_path, 'w') as f:
            f.write("# Release Report\n\n")
            f.write("Generated by **Lucid Design Lab** Build Automation\n\n")
            f.write("## Release Contents\n\n")
            f.write("| ZIP File | Size (MB) | Version | Project Path |\n")
            f.write("|----------|-----------|---------|-------------|\n")
            
            for (zip_path, zip_size), project_info in zip(zip_files, projects_info):
                size_mb = round(zip_size / (1024 * 1024), 2)
                f.write(f"| {zip_path.name} | {size_mb} | {project_info['version']} | {project_info['path']} |\n")
            
            f.write(f"\n## Total ZIPs: {len(zip_files)}\n")
            total_size = sum(size for _, size in zip_files)
            f.write(f"## Total Size: {round(total_size / (1024 * 1024), 2)} MB\n\n")
            
            f.write("## Notes\n")
            f.write("- All README.md files have been normalized\n")
            f.write("- Personal names have been removed from documentation\n")
            f.write("- Contact information standardized to: **lucidmonitor@gmail.com**\n")
            f.write("- All ZIPs include source code and build outputs where applicable\n\n")
            
            f.write("---\n")
            f.write("Support: **Lucid Design Lab** — contact: **lucidmonitor@gmail.com**\n")

    def run(self) -> None:
        """Main execution method."""
        print("=== Lucid Design Lab Release Builder ===")
        print(f"Workspace: {self.workspace_root}")
        print(f"Release directory: {self.release_dir}")
        
        # Clean release directory
        if self.release_dir.exists():
            shutil.rmtree(self.release_dir)
        self.release_dir.mkdir()
        
        # Scan for projects
        print("\n--- Scanning for projects ---")
        projects = self.scan_projects()
        
        if not projects:
            print("No projects found in workspace!")
            return
            
        print(f"Found {len(projects)} project(s):")
        for project in projects:
            print(f"  - {project.relative_to(self.workspace_root)}")

        # Process each project
        zip_files = []
        projects_info = []
        
        print("\n--- Processing projects ---")
        for project_path in projects:
            print(f"\nProcessing: {project_path.name}")
            
            # Normalize READMEs in project
            for readme in project_path.rglob("README.md"):
                print(f"  Normalizing README: {readme.relative_to(project_path)}")
                self.normalize_readme(readme)
            
            # Get version
            version = self.get_project_version(project_path)
            print(f"  Version: {version}")
            
            # Try to build
            build_success = self.build_project(project_path)
            if build_success:
                print(f"  Build: SUCCESS")
            else:
                print(f"  Build: SKIPPED (no build script or failed)")
            
            # Create ZIP
            zip_path, zip_size = self.create_zip(project_path, version)
            zip_files.append((zip_path, zip_size))
            
            projects_info.append({
                'name': project_path.name,
                'path': str(project_path.relative_to(self.workspace_root)),
                'version': version,
                'build_success': build_success
            })
            
            print(f"  ZIP: {zip_path.name} ({round(zip_size / (1024 * 1024), 2)} MB)")

        # Generate checksums and report
        print("\n--- Generating checksums and report ---")
        self.generate_checksums(zip_files)
        self.generate_report(zip_files, projects_info)

        # Create a comprehensive workspace ZIP
        print("\n--- Creating comprehensive workspace ZIP ---")
        workspace_zip_path, workspace_zip_size = self.create_workspace_zip()
        zip_files.append((workspace_zip_path, workspace_zip_size))
        
        # Regenerate checksums with workspace ZIP
        self.generate_checksums(zip_files)
        
        # Add workspace to projects info
        projects_info.append({
            'name': 'Complete-Workspace',
            'path': '/',
            'version': '1.0',
            'build_success': True
        })
        
        # Regenerate report with workspace ZIP
        self.generate_report(zip_files, projects_info)

        # Final output
        print(f"\n=== RELEASE COMPLETE ===")
        print(f"Created {len(zip_files)} ZIP files in {self.release_dir}")
        print("\nGenerated files:")
        for zip_path, zip_size in zip_files:
            print(f"  {zip_path} ({round(zip_size / (1024 * 1024), 2)} MB)")
        print(f"  {self.release_dir / 'CHECKSUMS.txt'}")
        print(f"  {self.release_dir / 'RELEASE_REPORT.md'}")
        
        print(f"\nAll ZIPs are ready for distribution from: {self.release_dir.absolute()}")


if __name__ == "__main__":
    builder = ReleaseBuilder()
    builder.run()