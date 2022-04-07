# How to use

Get into this directory
`docker build -t dockerfiledemo:1.0 .`



Use default entrypoint + cmd in dockerfile
`docker run -it --rm dockerfiledemo:1.0`
output would like:
Hello World
The results of add is: 300








Use input command
`docker run -it --rm dockerfiledemo:1.0 Samuel 10 20`
output would like:
Hello Samuel
The results of add is: 30
