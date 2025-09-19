# Discord Username Checker Setup

## Required Files

Create these files in the same folder as your Python scripts:

### 1. usernames.txt
```
username1
username2
username3
```
**Format:** One username per line

### 2. proxy.txt (Optional)
```
http://username:password@proxy-server:port
```

Leave this file empty or don't create it to run without proxy.

## Installation

Install required packages:
```bash
pip install requests colorama
```

## Usage

1. Put usernames in `usernames.txt`
2. (Optional) Add proxy to `proxy.txt`
3. Run the checker:
```bash
python main.py
```

## Configuration

Edit `config.py` to change:
- `MAX_THREADS`: Number of concurrent checks (default: 100)
- `INPUT_FILE`: Default username file (default: usernames.txt)
- `OUTPUT_FILE`: Where to save available usernames (default: available_usernames.txt)
- `REQUEST_TIMEOUT`: Timeout for requests in seconds (default: 10)

## Output

Available usernames are saved to `available_usernames.txt`