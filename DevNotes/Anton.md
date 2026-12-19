Issue:
1. No module named 'fastembed'
2. No docker and local support.
3. Docker Issues at the image building
Fixes:
1. pip install "qdrant-client[fastembed]
2. fixed the services/web.app.js with docker and local seperate variables and seperate methods for local and docker chats. i have set the local one active simple comment and un-comment the lines as necesary.  
3. By passing image build and directly using docker main containers for the tesks.