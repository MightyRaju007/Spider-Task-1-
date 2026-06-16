The follwing patterns are defined as dangerous-
	1) rm -rf / -> this will delete the root directory directly, hence possibly the most dangerous command possible
	2) rm -rf /* -> deletes everything inside the root directory, so it may pass the basic security checks since it doesn't directly target the root
	3) mkfs -> formats the entire filesystem and creating a new filesystem on it 
	4) dd if= -> can clone or wipeout the entire disk 
	5) shutdown -> forces the system to shutdown
	6) reboot -> forces the system to reboot
	7) halt -> terminates all the processes on the system 
	8) poweroff -> stops the operating system 
	9) :(){:|:&};: -> fork bomb, rapidly calls the same function repeatedly and uses up all available memory, leading the system to ultimately crash
	10) chmod -R 777 / -> recursively changes all the file permissions to rwx for the owner, group and others 
	11) chown -R -> it is dangerous to change all the file permissions recursively (we can remove 10 since 11 covers it)
	12) truncate -> shirinks files to the given size, destroying all the data it has
	13) shred -> overwrites the file's data multiple times which makes recovering it almost impossible

The following lines are rejected in the environment files-
	1) Space around equals -> improper syntax, it will most likely be taken as a command and through an error
	2) Hyphen in name -> improper syntax 
	3) Unnecessary quotes -> can lead to misinterpretations relating to variable and string substitutions
	4) Lines the modifies system variables like PASSWORD, SECRET, TOKEN and PATH 
	5) The variable names should start with a capital letter and the name should have atleast one character 

The main hurdle that I encountered was while deleting unsafe curl/wget commands, since the pattern to be deleted already has / in them, it breaks how the sed command interprets it
(i.e what to change to what, where the command ends) 
I was able to solve it by chnging the sed delimiter from / to # since the curl/wget wont have # in them (hopefully) 
