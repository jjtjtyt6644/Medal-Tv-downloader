# Medal.tv Bulk Downloader

A Python tool to download all your Medal.tv clips in bulk — organized, deduplicated, and ready to go.

---

## Features

- Downloads all your clips as `.mp4` files in one run
- Automatic file naming by upload date and title
- Skips already-downloaded clips using a local cache
- Batch processing with polite rate limiting
- Customizable title format and output directory

---

## Requirements

- Python 3.10+
- No external packages required

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/jjtjtyt6644/Medal-Tv-downloader.git
cd Medal-Tv-downloader
```

### 2. Set up configuration

Copy the example config:

```bash
cp src/example.config.json src/config.json
```

Open `config.json` and set your username:

```json
{
  "username": "your_medal_username"
}
```

### 3. Export your cookies

The downloader needs your browser cookies to authenticate with Medal.tv.

1. Install [Cookie-Editor](https://cookie-editor.com/) for your browser
2. Visit [medal.tv](https://medal.tv) and make sure you're logged in
3. Open Cookie-Editor and export your cookies as JSON
4. Paste the result into `config.json`:

```json
{
  "username": "user123",
  "cookies": [
    {
      "domain": ".medal.tv",
      "name": "cookie_name",
      "value": "cookie_value",
      "httpOnly": true,
      "secure": true,
      "sameSite": "Lax",
      "path": "/",
      "hostOnly": false,
      "session": false,
      "storeId": null,
      "id": 1
    }
  ]
}
```

> Include **all** cookies exported by Cookie-Editor — don't trim the list.

---

## Configuration Options

| Key          | Description                                               | Example                      |
|--------------|-----------------------------------------------------------|------------------------------|
| `username`   | Your Medal.tv username                                    | `"user123"`                  |
| `cookies`    | Exported browser cookies array                            | see above                    |
| `cacheFile`  | Path to track downloaded clips across runs                | `"downloads/downloads.txt"`  |
| `titleFormat`| Filename template — use `{date}` and `{title}` as placeholders | `"{date} - {title}"`    |

---

## Running the Downloader

```bash
python src/main.py
```

Or using Make:

```bash
make run
```

Clips are saved to the `downloads/` folder, named by upload date and title.

---

## Docker

Add `config.json` to the project root (not `src/`), then:

```bash
make build
make run-docker
```

---

## Troubleshooting

**Cookies not working?**
Make sure you exported all cookies from Cookie-Editor while logged in to Medal.tv. Partial exports or expired sessions will cause auth failures.

**Clips already downloaded being skipped?**
That's expected — set a `cacheFile` path in `config.json` to persist this across runs. If you want to re-download everything, clear or remove the cache file.

---

## Contributing

Fork the repo, make your changes, and open a pull request. All contributions welcome.

---

## License

MIT — see [LICENSE](LICENSE) for details.