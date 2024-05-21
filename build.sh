#!/bin/bash
##example usage:
#./build.sh model-examples/whisper 1.0.0 hypercycle
#./build.sh api-examples/ztranslate 0.5.1 localhost:5000

if [ "$2" == "auto" ]; then
  version=$(cat "$1/VERSION");
else
  version="$2";
fi

if [ -z $1 ]; then
    echo -e "Example usage:\n\n./build.sh model-examples/whisper 1.0.0 hypercycle"
    echo -e "./build.sh api-examples/ztranslate 0.5.1 localhost:5000"
    echo -e "./build.sh compute-examples/cost_tester auto localhost:5000"
    exit 1
fi

cd "$1" || exit

last_folder=$(basename "$1")
export DOCKER_DEFAULT_PLATFORM=linux/amd64

if [[ "$3" == "localhost:5000" ]]; then
    docker image rm "$3/$last_folder:$version"
fi

docker buildx build --file "./Dockerfile" --platform linux/arm64,linux/amd64 -t "$3/$last_folder:$version" . --load

if [ "$version" == "latest" ]; then
    version=$(cat "./VERSION");
    echo "docker tag $3/$last_folder:$version $3/$last_folder:$version"
    docker tag "$3/$last_folder:$version" "$3/$last_folder:$version";
fi

if [[ "$4" == "--nopush" ]]; then
    exit 1;
else
    docker push "$3/$last_folder" --all-tags
fi
