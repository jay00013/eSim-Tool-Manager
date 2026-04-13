# eSim Automated Tool Manager (prototype)
**A cross-platform, decoupled Command line interface for managing eSim's EDA and simulation tools**

## Executive Summary
The eSim Automated Tool Manager is a lightweight, Python-based CLI utility designed to handle the installation and version tracking of complex electronic design and simulation software. Prioritizing modularity and security, this prototype decouples execution logic from configuration data, ensuring a scalable architecture that can easily adapt to new tools and operating systems without requiring too many core code modifications.



## Table of Contents:
- Design Document

    - Overall Architecture
    - Module Breakdown
    - Component Interactions
- Code Implementation

- Instructions for Execution

    - Pre-requisites
    - Known Limitations and OS Restrictions
    - Setup
    - Usage Commands

- Architectural Decisions & Design Rationale

- Known issues and bugs
- Presentation

--- 

## 1: Design Document

### 1. Overall Architecture
This prototype employs a **Data-Driven Execution Architecture**. The fundamental design philosophy separates the Python execution from the tool-specific configuration parameters.

Instead of hardcoding package manager commands (like `apt`, `brew`, or `pip3`) directly into the scirpt, all binaries, commands and flags are stored in an external, OS-agnostic JSON registry (`registry.json`). This ensures high maintainability, adding support for a new operating system or a new tool requires only a registry update and not a software patch.


### 2. Module Breakdown
The application consists of three primary modules:
- **The Data Layer (registry.json)**
    
    Acts as the central configuration database. It maps individual tools (e.g., `ghdl`, `kicad`) to their respective package ID's, installation verbs, and update commands across multiple operating systems (Linux, Darwin, Windows).

- **The Core Engine (`manager.py` / `eSimToolManager` Class)**

    The execution layer responsible for environment validation and system interaction.

    - **Validation:** Initializes by verifying the host OS. *In this prototype phase, for `linux`, it enforces a Debian/Ubuntu environment by checking for `/etc/debian_version` to ensure compatibility with `apt` commands.*
    - **Execution (`_run_command`):** A secure wrapper around Python's `subprocess` library. It intelligently routes the standard output - capturing it invisibly for internal version parsing, or streaming it live to the terminal to allow user interaction with native installation prompts.
    - **Parsing (`_extract_version`):** A robuts regex utility that cleans terminal output, stripping invisible ANSI colour codes to accurately isolate semantic version strings. 
- **The Interface Layer (`argparse` CLI)**

    Provides a keyboard-driven, terminal-centric user interface, translating user intents (`info` and `install`) into class method executions.

### 3. Component Interactions
- **Initialization Flow:** Upon execution, the script ingests `registry.json`, identifies the host system architecture via the platform module, and loads the appropriate subset of execution commands into memory.
- **Status Checking (`info` command):** The engine manages a sequence of background processes. It first updates the local package index (e.g., `sudo apt update`) exactly once per session to ensure efficiency and also to make sure the system and thus the packages are kept updated. It then queries the local system for available versions (`<tool_name> --version`), queries the remote repository for latest available versions, pipes both standard outputs through the regex parser (`_extract_version`), and formats the comparisons into an aligned terminal table.
- **Installation Flow (`install` command):** The CLI receives a target tool, retrieves the specific command sequence from the registry, injects necessarry flags (like `-y` or `--cask`), and executes the system call with `shell=False` to prevent shell injection vulnerabilites. Live standard output is piped back into the terminal.

---
## 2: Code Implementation

The functioning prototype is included in this submission repository:
- manager.py
- registry.json

(*Note: The codebase utilizes standard Python libraries exclusively, avoiding bloated external dependencies while implementing professional error handling for `subprocess` failures and `KeyboardInterrupt`(s)*)

---
## 3: Instructions for Execution
### 1. Pre-requisites
- **Network:** An active internet connection to update local repositories and update packages subsequently.
- **Python (Python3):** Please refer to the Official Download page [here.](https://www.python.org/downloads/)
  - **Pip (Python package installer):** Please refer to the Official Pip Installer documentation [here.](https://pip.pypa.io/en/stable/installation/)
- **Sudo:** `sudo` privileges are required, as the script invokes standard system package managers. Please make sure to add the sudo command if you are running this script on a docker container or a minimal installation of linux.
- **Homebrew Package Manager (MacOS):** Run the following command in your terminal
  ```
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  ```
  or refer to the Homebrew homepage [here.](https://brew.sh/)
- **Scoop Package Manager (Windows):** Run the following command in your terminal 
  ```
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  Invoke-RestMethod -Uri https://get.scoop.sh | Invoke-Expression
  ```
  or refer to the Scoop homepage [here.](https://scoop.sh/)

    - **Scoop Buckets:** Please make sure to add the `extras` bucket (package list) of scoop, which contains all the packages that the default `main` bucket does not (e.g., kicad, ngspice). That can be done using the following command: 
        ```
        scoop bucket add extras
        ``` 
- **eSim:** The official download executables can be found [here.](https://esim.fossee.in/downloads)
 
### 2. Known Limitations and OS Restrictions
While the registry architecture is OS-agnostic, certain tools (e.g., OpenModelica on macOS, Verilator on Windows) currently lack native package manager support in this iteration. These exceptions are safely caught by the environment validator.

Here is a description of how some of those Limitations can be resolved:
- **Openmodelica**
    - **On Linux/MacOs:** While a direct executable build is not directly available, one can refer to the official homepage of Openmodelica - https://openmodelica.org/ . The `Download` section provides further assistance.
    - **On Windows:** While `scoop` doesn't provide a direct `.exe` file in one of it's buckets, I made a custom bucket with just the openmodelica `scoop manifest`. 
    
        Here is how you can add the custom bucket I made containing the OpenModelica executable.
        
        Add my git repository containing the `manifest` file
        ```
        scoop bucket add <custom_bucket_name> https://github.com/jay00013/my_scoop_bucket
        ```
        Replace the <custom_bucket_name> with your name of choice.

- **Verilator (Windows):** While I could not find a direct build for Windows, it can be run with the help of MSYS2. Here is how MSYS2 can be downloaded.
    ```
    scoop install msys2
    ``` 
    Once installed, the MSYS2 package manager (`pacman`) can be used to install Verilator.
    Update the local package index first using:
    ```
    pacman -Syu
    ```
    Then, install Verilator using:  
    ```
    pacman -S mingw-w64-ucrt-x86_64-verilator 
    ```
    Since Verilator translates Verilog/SystemVerilog into C++ code, simply installing Verilator isn't enough; you also need a C++ compiler (GCC) and build tools (Make) to actually run the generated code.
    ```
    pacman -S mingw-w64-ucrt-x86_64-gcc make
    ```
    Check the installation using:
    ```
    verilator --version
    g++ --version
    ```


- **SkyWater SKY130 PDK:** Can be installed and managed using `Volare`. You can read more on the Official Github README.md of Volare [here.](https://github.com/chipfoundry/volare/blob/main/Readme.md)


### 3. Setup
Please ensure that `manager.py` and `registry.json` are cloned and located in the same directory. 
```
git clone https://github.com/jay00013/eSim-Tool-Manager
```
Then navigate to the directory in your terminal.
```
cd eSim-Tool-Manager
```

### 4. Usage Commands
After you have successfully navigated to the directory in your terminal and execute the following:

1. **View the Help Menu**

    ```
    python3 manager.py -h
    ```
    or
    ```
    python3 manager.py --help
    ```
2. **Check Package Statuses**
    
    Updates the local package index and displays a comprehensive table of installed vs. latest versions.
    ```
    python3 manager.py info
    ```
3. **Install a Tool**
    
    Executes the target installation, streaming the native package manager output to the terminal.
    ```
    python3 manager.py install <tool_name>
    ```

    *Example:* `python3 manager.py install kicad`

    **Testing Protocol**

    1. Run the `info` command to verify the registry loads correctly and identify a tool listed as `"Not installed"`.
    2. Run the `install <tool_name>` command for that specific tool. Allow the installation to complete.
    3. Run the `info` command again. The target tool should now dynamically update to `"Installed (Up to date)"` reflecting the exact semantic version pulled from the system.

---
## 4: Architectural Decisions and Design Rationale

During the development of this prototype, several key design choices were made to prioritize security, scalability, and predictable behavior:

- **JSON-Based Configuration Registry**

  - *Decision:* Utilizing an external `registry.json` instead of hardcoding execution commands with the Python script.

  - *Rationale:* This adheres to the principle of Separation of Concerns.

- **Strict OS Enforcement (Debian/Ubuntu)**

    - *Decision:* Actively halting execution on non-Debian environments during this prototype phase.
    - *Rationale:* Ensures system stability. Due to the current package configurations relying heavily on `apt` dependencies, failing with a clear warning is vastly preferable to executing unsupported commands that could lead to unpredictable system behaviour or broken installs.
- **Standard Library Exclusivity**

    - *Decision:* Building the script entirely with Python's built-in-modules (`argparse`, `subprocess`, `json`, `re`, `platform`).
    - *Rationale:* Maximises out-of-the-box protability. 

- **Secure Subprocess Execution (`shell=False`)**

    - *Decision:* Executing system calls as strict lists/arrays rather than raw shell strings.
    - *Rationale:* This is a security measure. Passing commands directly to the OS prevents shell injection vulnerabilities, ensuring that arbitrary or malformed input cannot be executed by the host's command line interpreter.
  
- **Regex-Driven Output Parsing**

    - *Decision:* Implementing custom regular expressions to clean colour codes from standard terminal outputs.
    - *Rationale:* Package managers often inject hidden formatting characters for terminal aesthetics, which breaks standard string matching. Stripping these visual formats ensures accurate, semantic version extraction regardless of the user's specific terminal emulator configuration.

- **Scoop as a package manager for Windows**
  
    One of the reasons why I chose `scoop` to be the package manager of choice on `Windows`, rather than `chocolatey` or even `winget` is because the latter's package lists are 'closed source'. Users cannot add and distribute packages of their own. Since scoop provides freedom when it comes to package distribution due to its decentralized nature, it was my package manager of choice for this project. (Even made an OpenModelica manifest for this project prototype). I believe this freedom can help the project scale in the future.

- **Use of existing or popular package managers**

    Using built in package managers like `apt` for linux (Debian/Ubuntu) or popular ones like `scoop` or `brew` was due to the following reasons:

    - **Delegation of Dependency Management**
    Modern EDA and simulation tools (like KiCad or Verilator) have complex, deeply nested dependency trees. Native package managers possess sophisticated topological sorting algorithms to handle dependency resolution automatically.
    
    - **Inheriting Cryptographic Security**
    Native package managers automatically apply GPG signature verification and checksum validations, ensuring that downloaded binaries have not been tampered with.

    - **Preserving System State and Integrity**
    Native package managers are deeply integrated with the host system. They know exactly where binaries should live and how to properly generate system symlinks and safely update the $PATH variable.

    - **Lean Architecture and Maintainability**
    Keeps the Python codebase focused strictly on orchestration and configuration parsing
---
## 5: Known Bugs

- *(On Windows)* `ghdl` shows an outdated version number if you already had eSim installed beforehand on your system. The latest version can be installed using `python3 manager.py install ghdl` but the subsequent `python3 manager.py info` command still shows the outdated version.

- *(On MacOS)* After the installation of `ghdl`, Apple's `Gatekeeper` (built in malware protection system), blocks the script from executing `ghdl`, since it doesn't have an Apple Developer's signature. What we need to do is remove the `com.apple.quarantine` attribute that `Gatekeeper` assigns to `ghdl` using:
    ```
    sudo xattr -r -d com.apple.quarantine /opt/homebrew/Caskroom/ghdl/
    ```
    to make it work without generating any further warnings.
---
## 6: Presentation Details
Link to the video presentation [here.](https://drive.google.com/file/d/156ZiVocuYqH5OSlV6ZUOVDBXhhEEV8mm/view?usp=sharing)

0:00 - 0:25 : Introduction

0:25 - 4:14 : Command Usage in the terminal

4:15 - 10:20 : Source Code overview