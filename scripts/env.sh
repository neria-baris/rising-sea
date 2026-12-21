# Source this to load the API keys from the Windows user environment (they are never printed or stored).
for k in TINKER_API_KEY JEV_API_KEY; do
  export $k="$(powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable('$k','User')" | tr -d '\r\n')"
done
PY=C:/Users/pc2/.venvs/rising-sea/Scripts/python.exe
