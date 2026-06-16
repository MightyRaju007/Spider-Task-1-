Since everything given in the task pdf was completely unheard of by me, I was very confused regarding how I should approach learning and then actually doing the task. So, I 
plugged in all the task details, deadlines and my existing knowledge level (zero.zero) into claude and asked it to generate a day by day plan to complete the task. This was the 
primary thing I used AI for. Then I also depended on AI for explanations of tougher concepts or commands that I could not understand from the documentation, code review and 
debugging. After completing the task I can say that I can explain all the processes used by myself, but will probably struggle with the actually writing the code and syntax all on my
own. All in all, I have tried to keep the use of AI to the minimum :). 


I started by learning what it is and what problems does it solve. After that I moved on to understanding the basic workings of Docker and came across the concept of image and 
containers with image being a symbolic for a recipe and the container being symbolic for the actual dish. 

After that I moved onto understanding how docker builds things, using a Dockerfile. I learnt and noted the commands required to build an image using a Dockerfile- FROM (base image),
WORKDIR (Base folder for container), COPY (copying files from my device into the the image), RUN (installing the dependencies and setup scripts (npm for Java), CMD (What runs while
the container is running), EXPOSE (Setting the virtual port for the application (which actually redirects to another port while running)), ENV (for setting the environment variables)

Then I learnt about Docker layers and caching, how the order of commands in the dockerfile is essential in determining the runtime and memory requirements of the container and image
building. So basically the constants which should probably never change would go on the top, followed by the more dynamic things, so that docker can reuse them while rebuilding.

Then I came accross the terminal commands for Docker-
	1) docker build -t image_tag -> build a new image with a tag
	2) docker run image_tag -> run a container from an image
	3) docker run -p 8080:80 image_tag -> run the image with port mapping (forwarding the docker port declared by EXPOSE to the real machine port)
	4) docker ps -> see running containers
	5) docker images -> lists all docker images 
	6) docker rm container_id
	7) docker stop container_id
	8) docker rmi image_tag

After this, I tried to pull and run the official Nginx image from dockerhub using docker run -p 80:80 nginx and went to localhost on my browser to see if the container was running.
This showed me how I can install and run a complete web server like Nginx without the actual need to download anything.

With the basics of Docker cleared, I started working on the actual task, step 1 was to clone the git repository, after that I tried understanding the basic working of the code
	1) Dependicies Used by the frontend - React
	2) Backend is written in Go language and the database is using PostgreSQL
	3) I could find the username and password for admin along with the environment variables in the Readme 
	4) The database was initialised and seeded with SQL
	5) Frontend build command -> Vite 

Then I installed Go (backend), Node.js (frontend) and PostgreSQL and created a database in postgreSQL named cr45 so that the backend has access to an empty data to migrate all the
data to.
After I tried running the backend and frontend locally.
While running the backend, I ran into a psql error 
	psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  Peer authentication failed for user "postgres"
Then after plugging it into claude I got to know that it is because my os (rajucoder420) and postgresql (postgres) didn't match and hence it was not able to authenticate the user.
I fixed this by temporarily switching to postgres user in the terminal (using sudo -i -u postgres (blew my line that we could do this for any user)) then ran psql and created the 
cr45_reduced database and exited.
I did not set any environment variables specifically since the code already had defaults set, so I just run -> go run ./cmd/server
Now since the backend was running, I now tried running the frontend locally in another terminal 
	first installed the dependencies -> npm install 
	then ran it -> npm run dev
Now to test the override, I plugged in the password (classrep123). All the features seemed to be working perfectly so the local run for backend and frontend was successful :)

Next I moved onto understanding the concept of multi stage builds and how after one build, go compiles a single binary file and we no longer need the Go compiler and extra tools
anymore, which meant we could just run the container using the single binary file.
So after the building part, I had to start the running section with a base image of alpine linux (which is the most minimal possible linux distribution) and then copy the binary 
file the builder and then run the file. 
Then I moved on to write the backend Dockerfile-

	BUILD STAGE
	1) Base image -> FROM golang:1.26 as builder ( the 'builder' tag is neccessary to call it in the running part to copy the binary file)
	2) I set the default directory -> WORKDIR /app
	3) Installed the primary dependencies first -> COPY go.mod go.sum ./ followed by RUN go mod download
	4) Next I had to copy rest of the files from the backend directory to the /app directory -> COPY . .
	5) Then I had to run the go builder -> RUN CGO_ENABLED=0 go build -o /app/server ./cmd/server
		The CGO_ENABLED=0 is for the alpine linux to run smoothly afterwards since it does not have any preinstalled c libraries 

	RUN STAGE
	1) Base image -> FROM alpine:latest 
	2) I had to install the postgresql client (with no cache flag)-> RUN apk add --no-cache postgresql-client
	3) Default directory -> WORKDIR /app
	4) Copy the compiled binary file from the build phase -> COPY --from=builder /app/server
	5) Set the default listen port -> EXPOSE 8080
	6) Finally the CMD command -> CMD["./server"]

Then the .dockerignore to ignore the DOCS.md file
Then I ran the build -> docker build -t cr45-backend .
And then checked the images -

IMAGE                 ID             DISK USAGE   CONTENT SIZE   EXTRA
cr45_backend:latest   8e14236a3c01       43.6MB         13.7MB     
hello-world:latest    96498ffd522e       25.9kB         9.49kB    U 
nginx:latest          5aca99593157        241MB           66MB    U
	 
The backend image was made successfully :)

Next, the frontend Dockerfile
First had to learn a little about Nginx -
	1) Web server for JS and HTML 
	2) Forwards requests from frontend to backend (Reverse Proxy) 
So the Nginx reads the index.html and sends it to the browser to start the react app and also fowards the api calls from the react app to the go backend

Then I came across SPA ( Single Page Application ) which basically says that since the entire application is based on one html file (index.html), react's js handles all the \
different pages internally inside the browser. But when we try to directly go to one of these internal locations, Nginx will search for them on the disk explicitly, but since it
won't find anything, it will throw a 404 error.
        Solution -> tell the Nginx file to just serve index.html incase a file is not found (try_files)
	We have to add these settings to a seperate nginx.conf file
We have to also set all the /api/ forwarding location to the backend in the nginx.conf file (the conf file will listen at port 80)
Now the frontend Dockerfile-
	BUILD STAGE
	1) Base image -> FROM node:20-alpine AS builder
	2) WORKDIR /app
	3) copy dependencies -> COPY package.json package-lock.json ./
	4) Install all the packages from packages.json -> RUN npm install
	5) COPY . .
	6) Build the react app -> RUN npm run build 
	
	RUN STAGE
	1) FROM nginx:alpine
	2) Copy the built files
	3) Copy the nginx.conf file
	4) Set the listening port 
	5) CMD command set with daemon off so that Nginx runs as a foreground process 


 After this the frontend image was also built successfully 


Now we move onto Docker compose to connect all the conatiners and run them together (docker-compose.yml)-
	We use a pre built image for the database and rebuild the backend and frontend under the services section 
	Then we connect the ports for the frontend and backend respectively
	Setting the environmental variables -
		Database -> POSTGRES_USER, POSTGRES_PASSWORD, POSTGRESS_DB
		Backend -> DATABASE_URL, APP_SECRET, HTTP_ADDR
	Set the depends_on -
		frontend -> backend
		backend -> database
			But there is another problem, setting the depends_on on the backend service only ensures the database container to start before the backend and not actually
			the postgresql service inside it, so since the backend will send a signal as soon as the database container starts, it will through an error.
			To solve this we have to write a waiting bash script so that the backend starts only after postgres has started (using pg_isready)
			So I then wrote the wait.sh script and updated the backend Dockerfile
		
	Now we have to setup a named volume apart from services since without that, the databse will be deleted when the docker compose is down, so we create a named volume that 
	lives on our computer so that the docker compose doesn't have to start from a fresh new database everytime we run it.

After all this I ran-
	docker compose up --build
Then I ran into the error that the frontend was auto exiting in between itself, but that was because I did not add the "daemon-off" to the CMD command in the RUN STAGE of the 
frontend Dockerfile, after adding that, the application was working successfuly but some parts were giving a 404 error (this was due to a mixing backslash in nginx.conf proxy_pass)

Then finally all the functionalities seemed to be running and good to go 
Then I tried changing some data and restarting the application to see if it was saving the changes to the database, and that was also working as expected :)
