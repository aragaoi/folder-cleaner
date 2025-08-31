# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Scheduled Cleaning**: Periodic automatic cleaning with configurable intervals
- **Scheduler Module**: New `FolderCleanerScheduler` class for automated operations
- **Multiple Schedule Types**: Daily, weekly, hourly, and custom interval scheduling
- **Daemon Mode**: Background scheduler process for continuous operation
- **Time-Based Scheduling**: Specify exact times for daily/weekly runs
- **Auto-Delete Scheduling**: Option to enable automatic deletion for scheduled runs
- **CLI Integration**: New `--schedule`, `--time`, `--interval`, `--auto-schedule`, and `--daemon` flags
- **Background Processing**: Threaded scheduler with proper daemon thread handling
- **Schedule Management**: View current schedule and clear all scheduled jobs

*Future improvements and features*

## [1.0.0] - 2025-08-27

### Added
- **Initial Release**: First stable version of Folder Cleaner
- **Core Functionality**: Sensitive file detection and cleanup from multiple folders
- **Interactive Setup**: First-time configuration wizard for sensitive file categories
- **Category-Based Detection**: Predefined categories for different types of sensitive files
- **Pattern Management**: Configurable patterns for each category
- **Multi-Folder Support**: Monitor and clean multiple directories simultaneously
- **Rich Terminal Interface**: Colored output and interactive file selection
- **Multiple Operation Modes**: Interactive, dry-run, and auto-delete modes
- **Configuration Persistence**: JSON-based configuration file
- **Cross-Platform Terminal Support**: Native Unix terminal handling
- **Project Refactoring**: Complete reorganization and cleanup of project structure
- **Generic Package Name**: Renamed from "downloads-cleaner" to "folder-cleaner" for broader use
- **Improved Architecture**: Better separation of concerns with dedicated file selector class
- **Simplified Unix-Native Interface**: Clean, lightweight interactive selection using native terminal capabilities
- **Enhanced Interactive Selection**: Context-aware selection modes for all configuration lists
- **Visual Selection Indicators**: Checkboxes (☐/☑) for multi-select, radio buttons (○/●) for single-select
- **Improved User Experience**: Clear instructions and intuitive navigation for each selection type

### Changed
- **Package Structure**: Reorganized source code into cleaner, more logical structure
- **Interactive Selection Implementation**: Simplified to use native Unix terminal handling for better reliability
- **Interactive Selection Behavior**: Different selection modes based on context (multi-select vs single-select)
- **Selection Interface**: Updated visual indicators and instructions for better clarity
- **Setup Flow**: Enhanced category selection, folder configuration, and pattern management
- **Dependencies**: Removed unnecessary packages and simplified requirements

### Fixed
- **Code Organization**: Fixed import issues and improved module structure
- **Selection Logic**: Fixed inappropriate multi-selection for single-choice scenarios
- **User Interface**: Improved clarity of selection instructions and visual feedback
- **Code Simplicity**: Removed unnecessary dependencies for cleaner, more maintainable code

## [1.0.0] - 2025-08-27

### Added
- **Initial Release**: First stable version of Folder Cleaner
- **Core Functionality**: Sensitive file detection and cleanup from multiple folders
- **Interactive Setup**: First-time configuration wizard for sensitive file categories
- **Category-Based Detection**: Predefined categories for different types of sensitive files
- **Pattern Management**: Configurable patterns for each category
- **Multi-Folder Support**: Monitor and clean multiple directories simultaneously
- **Rich Terminal Interface**: Colored output and interactive file selection
- **Multiple Operation Modes**: Interactive, dry-run, and auto-delete modes
- **Configuration Persistence**: JSON-based configuration file
- **Cross-Platform Terminal Support**: Native Unix terminal handling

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
