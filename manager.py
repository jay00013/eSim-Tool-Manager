import argparse
import json
import os
import platform
import re
import subprocess
import sys

REGISTRY_FILE = "registry.json"

class eSimToolManager:

    def __init__(self):
        self.os_type = platform.system().lower()

        #we can only allow Debian/Ubuntu linux systems right now since this script uses 'apt'
        if self.os_type == "linux":
            if not os.path.exists("/etc/debian_version"):
                print(f"Error: This script is configured exclusively for Debian/Ubuntu environments right now. Please wait while we work on supporting your distro too :)")
                sys.exit(1)

        self.registry = self._load_registry()

    
    def _load_registry(self):
        #load the json registry file
        if not os.path.exists(REGISTRY_FILE):
            print(f"the required Registry file: {REGISTRY_FILE} not found!")
            sys.exit(1)
        with open(REGISTRY_FILE) as f:
            return json.load(f)


    def _run_command(self, command, live_output=False):     #default argument value for live_output when no explicit value is passed...
        #Skip empty commands
        if not command or not command[0]:
            return False, f"Configuration Error: Missing command definitions for OS: {self.os_type}"

        #execute shell command and returns result
        try:
            if not live_output:
                #capture result invisibly for parsing (for version checking and other tasks...)
                result = subprocess.run(
                    command,            #the OS expects a list here...
                    shell = False,      #to prevent shell-injection attacks, we feed our command straight to the OS
                    check = True,
                    capture_output = True,       #record stdout and stderr streams to memory
                    text = True
                )
                #if the code reached here with the check flag enabled as True, then our code successfully completed without throwing any errors
                #Therefore we can hardcode our return as True here instead of checking for result.returncode==0
                return True, result.stdout.strip()              
            else:
                #print directly to the screen (for installations and updates)
                result = subprocess.run(
                    command,
                    shell = False,
                    check = True,
                    text = True
                )
                return True, ""     #we don't return any text because it all went directly to the screen

        except subprocess.CalledProcessError as e:
            error_message = e.stderr.strip() if e.stderr else str(e)
            return False, error_message

        except Exception as e:
            return False, str(e)


    def _extract_version(self, sequence):
        # 1. Strip out invisible ANSI color codes (was making it difficult to parse version numbers)
        clean_sequence = re.sub(r'\x1b\[[0-9;]*m', '', sequence)

        match = re.search(r'(\d[\d\.]+)', clean_sequence)

        if match:
            return match.group(1)
        else:
            return ""


    def info(self):
        #Show status of all tools in the registry
        print(f"\n----------------------------------Package Information------------------------------------------\n")
        print(f"--------Updating the local package index in the background... Please wait for a moment...--------\n")
        print(f"{'Name':<20} | {'Version_Installed':<20} | {'Latest_Version_Available':<25} | {'Status':<50}")
        print("-" * 165)

        updated_once = False       #we only need to update the package manager once inside the loop

        #extract current version no. and latest version no. for all tools in the registry
        for tool, data in self.registry.items():

            os_name = data.get("command", {}).get(self.os_type)
            if not os_name:
                print(f"{tool} not available for OS: {self.os_type}")
                continue

            binary = os_name.get("bin", data.get("bin")) 
            version_flag = data.get("command").get(self.os_type).get("version_flag")
            pm = data.get("command").get(self.os_type).get("pm")
            update = data.get("command").get(self.os_type).get("update")
            check = data.get("command").get(self.os_type).get("check")
            
            # Handle edge cases where an OS doesn't have a package manager defined (like OpenModelica on MacOS)
            if not pm:
                print(f"{tool:<20} | {'N/A':<20} | {'N/A':<25} | {'Package Manager configuration not available for this tool. Please read the attached README.md':<25}")
                continue

            #check the installed version
            if "pip3" in pm:
                input = pm + [version_flag, tool]
            else:
                input = [binary, version_flag]
            result1, output1 = self._run_command(input)
            installed_version = self._extract_version(output1) if result1 else ""

            #update the local package repository just once
            if not updated_once:
                if "pip3" not in pm:
                    self._run_command(pm + [update])
                    updated_once = True

            #check the latest available version (compare the current version with the latest version)
            input = pm + check + [tool]
            result2, output2 = self._run_command(input)
            latest_version = self._extract_version(output2) if result2 else ""

            #check if the tool is installed
            if result1 : 
                #it is installed, now check how it compares to the latest version
                if result2 and latest_version:
                    if installed_version in latest_version:
                        status = "Installed. (Up to date)"
                    else:
                        status = "Installed. (Update available)"
                else:
                    #package manager check failed, but we still know that it is installed
                    status = "Installed. (Latest unknown)"
            else:
                status = "Not installed"

            #print the results safely handling empty strings
            disp_install = installed_version if installed_version else "None"
            disp_latest = latest_version if latest_version else "Unknown"
            print(f"{tool:<20} | {disp_install:<20} | {disp_latest:<25} | {status:<50}")

        print("\n")


    def install(self, tool):
        #Install the specified tool from the registry
        tool_data = self.registry.get(tool)
        if not tool_data:
            print(f"Error: The specified tool: {tool} not found!")
            return 

        os_name = tool_data.get("command", {}).get(self.os_type)

        #Construct the installation command in the form of a list to feed to subprocess.run() in _run_command()
        pm = os_name.get("pm")
        install = os_name.get("install")
        package_id = tool_data.get("package_id")
        flags = os_name.get("flags")

        #See if the current OS is supported
        if not os_name or not os_name.get("pm"):
            print(f"Error: Installation of {tool} is not supported on {self.os_type} directly as of now. Please read the attached README.md for further assistance.")
            return

        if flags:
            install_cmd = pm + [install , package_id] + flags
        else:
            install_cmd = pm + [install , package_id]
        
        print(f"Executing: {' '.join(install_cmd)}")
        result, output = self._run_command(install_cmd, live_output=True)

        if result:
            print(f"Tool: {tool} Installed sucessfully")
        else:
            print(f"Tool: {tool} could not be installed.")


def main():
    parser = argparse.ArgumentParser(description= "----------eSim Tool Manager----------", epilog= "**Please read the attached README.md for further assistance.\n")
    subparser = parser.add_subparsers(dest= "command", help="Avaliable commands")

    #the 'info' command
    subparser.add_parser("info", help="Check installed tools and their versions")

    #the 'install' command
    install_parser = subparser.add_parser("install", help="Install the specified tool")
    install_parser.add_argument("tool", type=str, help="Name of the tool to install")

    args = parser.parse_args()

    manager = eSimToolManager()

    try:
        if(args.command == "info"):
            manager.info()
        elif(args.command == "install"):
            manager.install(args.tool)
        else:
            parser.print_help()
            parser.print_usage()   
    except KeyboardInterrupt as e:
        print("\n\nKeyboard Interrupt operation detected by the user. Exiting...\n\n", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Error: An unexpected error occured: {e}\n\n", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()