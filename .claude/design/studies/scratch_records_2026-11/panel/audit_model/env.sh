export PYTHONPATH=$PWD:$(ls -d $PWD/libs/*/src | tr '\n' ':')
