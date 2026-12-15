FROM nginx:1.27-alpine

COPY services/web/nginx.conf /etc/nginx/conf.d/default.conf
COPY services/web/index.html /usr/share/nginx/html/index.html
COPY services/web/styles.css /usr/share/nginx/html/styles.css
COPY services/web/app.js /usr/share/nginx/html/app.js

EXPOSE 80
