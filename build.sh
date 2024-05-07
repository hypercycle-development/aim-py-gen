#!/bin/bash
if [ "$2" == "auto" ]; then
  version=$(cat "$1/VERSION");
else
  version="$2";
fi

cd $1
if [ -z $1 ]; then
    echo -e "Example usage:\n\n./build.sh projects/whisper 1.0.0 hypercycle"
    echo -e "./build.sh projects/ztranslate 0.5.1 localhost:5000"
else
    IFS="/"
    read -ra parts <<< "$1"
    last_folder="${parts[-1]}"
    export DOCKER_DEFAULT_PLATFORM=linux/amd64
    if [[ "$3" == "localhost:5000" ]]; then
        docker image rm "$3/$last_folder:$version-x86_64"    
    fi

    docker build --file "./Dockerfile" -t "$3/$last_folder:$version-x86_64" .
  
    if [ "$version" == "latest" ]; then
        version=$(cat "./VERSION"); 
	echo "docker tag $3/$last_folder:$version-x86_64 $3/$last_folder:$version-x86_64"
        docker tag "$3/$last_folder:$version-x86_64" "$3/$last_folder:$version-x86_64";
    fi

    if [[ "$4" == "--nopush" ]]; then
	exit 1;
    else
        docker push "$3/$last_folder" --all-tags
    fi
 
fi
