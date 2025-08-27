# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Cross-Platform Interactive Selection**: Replaced Unix-specific implementation with simple-term-menu library
- **Simplified Menu Interface**: Clean, lightweight interactive menus that work on all platforms
- **Enhanced Interactive Selection**: Cross-platform interactive selection for all configuration lists
- **Context-Aware Selection Modes**: Multi-selection for categories and patterns, single-selection for menus
- **Visual Selection Indicators**: Checkboxes (☐/☑) for multi-select, radio buttons (○/●) for single-select
- **Improved User Experience**: Clear instructions and intuitive navigation for each selection type

### Changed
- **Interactive Selection Library**: Switched from prompt_toolkit to simple-term-menu for simpler interface
- **Interactive Selection Behavior**: Different selection modes based on context (multi-select vs single-select)
- **Selection Interface**: Updated visual indicators and instructions for better clarity
- **Setup Flow**: Enhanced category selection, folder configuration, and pattern management

### Fixed
- **Cross-Platform Compatibility**: Fixed interactive selection to work on Windows, macOS, and Linux
- **Selection Logic**: Fixed inappropriate multi-selection for single-choice scenarios
- **User Interface**: Improved clarity of selection instructions and visual feedback

## [0.2.0] - 2025-08-27

### Added
- **Modular Architecture**: Refactored from monolithic to modular structure
- **Configuration Management**: Customizable settings with JSON config file
- **Enhanced File Detection**: Improved scanner with better pattern matching
- **Rich User Interface**: Colored terminal output and better UX
- **Interactive File Selection**: Keyboard-driven file selection interface
- **CLI Interface**: Multiple modes (interactive, dry-run, auto-delete)
- **Interactive Setup**: First-time configuration wizard
- **Package Management**: NPM scripts and Python package distribution
- **Development Tools**: Gitignore and project structure

## [0.0.1] - 2025-08-27

### Added
- **Basic File Detection**: Simple downloads cleaner with extension and pattern matching
- **Terminal Colors**: Basic color support for better readability

## [0.1.0] - 2025-08-27

### Added
- Initial project structure
- Basic file scanning functionality
- Sensitive file detection based on extensions and patterns
- Interactive file selection interface
- Dry-run and auto-delete modes
- Multi-folder support
- Category-based sensitive file detection
- Interactive setup for first-time users
- Pattern management system
- Configuration file support

### Changed
- Refactored from monolithic structure to modular architecture
- Improved sensitive file detection logic
- Enhanced user interface with colors and better UX

### Fixed
- Fixed configuration loading to properly replace defaults
- Fixed pattern matching to respect category selections
- Fixed PDF detection when categories are not selected
