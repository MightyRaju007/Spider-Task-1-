FROM node:20-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm install
#installing the dependencies first
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html 
COPY nginx.conf /etc/nginx/conf.d/default.conf
#copying the binary file and conf file 
EXPOSE 80
#setting the port 
CMD ["nginx", "-g", "daemon off;"] 
#running nginx 
