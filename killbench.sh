# stop my own benchmark loop (bench.py and the shell that restarts it)
for p in $(pgrep -f 'content/wb/bench.py'); do pp=$(ps -o ppid= -p $p | tr -d ' '); a=$(ps -o args= -p $pp); case "$a" in *bench*|*sh*) kill $pp;; esac; kill $p; done
sleep 4
pkill -f 'VLLM::EngineCore'
sleep 4
