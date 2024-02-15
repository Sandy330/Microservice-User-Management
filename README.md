# How to use

Get into this directory
`docker build -t dockerfiledemo:1.0 .`
标签参数后面的 . 代表docker build image 时从当前文件路径寻找dockerfile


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
