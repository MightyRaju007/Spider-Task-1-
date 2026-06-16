#!/bin/bash

DIRECTORY=/example_directory_path/ # this will be the cli
DESTRUCTIVE=/home/rajucoder420/devops_tasks/basic_task1/destructive.txt; #path to the file which lists all the destructive commands
destructive=$( cat "$DESTRUCTIVE" | tr '\n' '|' | sed 's/|$//' ); #replacing the line spacing in the destructive file with | and storing it in a variable (also removing the | at the end)
LOG=/home/rajucoder420/devops_tasks/basic_task1/vault_sweep.log; #log filepath
if [ ! -f "$LOG" ]; then #if the log file doesn't exist yet, we create it
	touch "$LOG";
fi
chmod 700 "$(dirname "$LOG")"; #setting the permissions for the log file (only owner has read and write permissions) (execute permissions do not make a difference here)

while IFS= read -r filepath; do #we read the file line by line
	filename=$(basename "$filepath");
	file_perm=$( ls -l "$filepath" | awk '{print $1}' | sed 's/-//' ) ; # to get perms, we use print the first column of the ls output and delete the -
	if grep -q "^#!" "$filepath"; then #we check if the file starts with a shebang (only then will it be a bash script)
		if grep -qE "$destructive" "$filepath"; then #we search for all the commands in the file matching those stored in the destructive variable using grep qE
			matches=$( grep -oE "$destructive" "$filepath" ); #we store all the matches (seperated by line breaks) in the matches variable
			while IFS= read -r match; do #now we transverse through the matches
				modified_match=$( echo "$match" | sed 's/\///g' ); #we remove all the extra / from the match
				echo "[WARN] <$filepath> _ Reason: <destructive command(s) found - $match>"; #display a warning for each match found
				timestamp=$( date '+%Y-%m-%d %H:%M:%S' ); #store the current timestamp
                        	echo "[$timestamp] [WARN] <$filepath> _ Reason: <destructive command found - $match>" >> "$LOG"; #log the warning
				read -rp "Do you want to remove the command - $match? (Y/N): " choice < /dev/tty; #ask the user if they want to remove the command (take user input from keyboard using input redirection to /dev/tty)
				if [ "$choice" == "Y" ]; then #if the user chooses Y
					sed -i "/$modified_match/d" "$filepath"; #delete the found match from the filepath
					echo "[$timestamp] [FIX] <$filepath> _ Action: <removed command - $match>" >> "$LOG"; #log the action
				else #if the user chooses N or any other input
					continue;
				fi
			done < <( echo "$matches" )
		fi
		if [ "$file_perm" == "rwxrwxrwx" ] || [ "$file_perm" == "---rwxrwx" ]; then #defining and checking if the file has dangerous permissions
			echo "[WARN] <$filepath> _ Reason: <insecure permissions>"; #warning message to the use
			timestamp=$( date '+%Y-%m-%d %H:%M:%S' ); #storing current timestamp
			echo "[$timestamp] [WARN] <$filepath> _ Reason: <insecure permissions>" >> "$LOG"; #logging the warning into the log file
			read -rp "Do you want to change the permission to read only (744): " choice < /dev/tty; #asking the user if they want to change the file permissions
			if [ "$choice" == "Y" ]; then
				sudo chmod 744 "$filepath"; #safer permission set only owner can rwx, it is read only for others
				echo "[$timestamp] [FIX] <$filepath> _ Action: <updated the file permissions to 744>" >> "$LOG"; #logging the action taken
			fi
		fi
		if cat "$filepath" | grep -qE "curl.*\|.*(bash|sh)|wget.*\|.*(bash|sh)"; then #checking the file for suspicious download commands
			matches=$( grep -oE "curl.*\|.*(bash|sh)|wget.*\|.*(bash|sh)" "$filepath" ); #storing all the matches in a variable
			while IFS= read -r match; do #transversing through the matches
				echo "[WARN] <$filepath> _ Reason: <suspicious downloads detected - $match>"; #warning message is printed for the user
				timestamp=$( date '+%Y-%m-%d %H:%M:%S' ); #current timestamp
				echo "[$timestamp] [WARN] <$filepath> _ Reason: <suspicious downloads detected - $match>" >> "$LOG"; #logging the warning message
                                read -rp "Do you want to remove the command - $match? (Y/N): " choice < /dev/tty; #user input for if they want to take action
                                if [ "$choice" == "Y" ]; then #if yes
                                        sed -i "\#$match#d" "$filepath"; #delete the match from the file ( we use # as a delimiter instead of \ as the command itself had '\')
					echo "[$timestamp] [FIX] <$filepath> _ Action: <removed suspicious download command - $match>" >> "$LOG"; #logging the action
                                else
                                        continue;
                                fi
                        done < <( echo "$matches" )
                fi
	fi
done < <( find "$1" -name "*.sh" ) #we find the user entered directory for files with the '.sh' extension
while IFS= read -r filepath; do #we are now checking all the '.env' type files
	valid_starts=$( grep -E "^[A-Z0-9_]+=" "$filepath" | grep -vE "PASSWORD|SECRET|TOKEN|export" | grep -vE "=['\"]" | grep -vE "^[^=]*-[^=]*=" ); #setting the valid starts
	filename=$( basename "$filepath" );
	directory=$( dirname "$filepath" );
	sanitized="$directory/$filename.sanitized"; #the sanitized version of the file
	touch "$sanitized"
	echo "$valid_starts" >> "$sanitized"; #the sanitized version will only have the valid starts
	valid_count=$( echo "$valid_starts" | grep -c "."); #number of valid starts
	total=$( grep -c "." "$filepath" ); #total lines
	invalid_count=$(( total - valid_count )); #count of invalid starts
	timestamp=$( date '+%Y-%m-%d %H:%M:%S' ); #current timestamp
	echo "[$timestamp] [INFO] $filepath Valid: $valid_count, Invalid: $invalid_count" >> "$LOG"; #logging the counts in the log file
	invalid_starts=$(grep -vFf <(echo "$valid_starts") "$filepath"); #all the invalid starts
	invalid_starts=$( echo "$invalid_starts" | tr '\n' ',' | sed 's/,$//' ); #replacing the line breaks with commas and removing the last trailing comma
	echo "[$timestamp] [SKIP] $filepath Rejected: $invalid_starts" >> "$LOG"; #logging the invalid starts
done < <( find "$1" \( -name ".env*" -o -name ".env.*" \) ) #searches the directory given by the user for all environment variable files.

