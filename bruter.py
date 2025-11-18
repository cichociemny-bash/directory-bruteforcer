#!/usr/bin/python3

import requests
import threading
import queue
import time
import signal
import argparse
import sys

wordlist_file = "/usr/share/seclists/Discovery/Web-Content/directory-list-2.3-small.txt"

resume = None

user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

stop_threads = False

def usage():
    print("Usage: bruter.py -u <url> -t <threads INT!>")
    print(" ")
    print("Example: bruter.py -u http://127.0.0.1 -t 5")
    sys.exit(0)

def build_wordlist(wordlist_file):
    with open(wordlist_file, "r") as fd:
        raw_words = fd.readlines()
    print(f"Loaded {len(raw_words)} words from the wordlist.")

    found_resume = False
    words = queue.Queue()

    for word in raw_words:
        word = word.rstrip()

        if resume is not None:
            if found_resume:
                words.put(word)
            else:
                if word == resume:
                    found_resume = True
                    print("Resuming process from %s" % resume)
        else:
            words.put(word)

    return words

def dir_bruter(word_queue, extensions=None):
    global stop_threads
    while not word_queue.empty() and not stop_threads:
        attempt = word_queue.get()
        attempt_list = []

        if "." not in attempt:
            attempt_list.append("/%s/" % attempt)
        else:
            attempt_list.append("/%s" % attempt)

        if extensions:
            for extension in extensions:
                attempt_list.append("/%s%s" % (attempt, extension))

        for brute in attempt_list:
            url = requests.compat.urljoin(target_url, requests.compat.quote(brute))
            try:
                headers = {"User-Agent": user_agent}
                response = requests.get(url, headers=headers)

                if response.text:
                    if response.status_code == 404:
                        pass
                    else:
                        print("[%d] => %s" % (response.status_code, url))

            except requests.RequestException as e:
                print("!!! %s => %s" % (str(e), url))
                pass

def signal_handler(sig, frame):
    global stop_threads
    print("\nCaught Ctrl+C signal. Stopping threads...")
    stop_threads = True

def main():
    parser = argparse.ArgumentParser(description="Web directory bruteforce tool.")
    parser.add_argument("-u", "--url", help="Target URL", required=True)
    parser.add_argument("-t", "--threads", help="Number of threads", type=int, required=True)

    args = parser.parse_args()

    global target_url
    global threads

    target_url = args.url
    threads = args.threads

    signal.signal(signal.SIGINT, signal_handler)

    word_queue = build_wordlist(wordlist_file)
    extensions = [".php", ".js", ".txt", ".db"]

    threads_list = []

    for i in range(threads):
        t = threading.Thread(target=dir_bruter, args=(word_queue, extensions,))
        t.start()
        threads_list.append(t)

    # Wait for all threads to finish
    for t in threads_list:
        t.join()

    print("All threads terminated.")

if __name__ == "__main__":
    main()
