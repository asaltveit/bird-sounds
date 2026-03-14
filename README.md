# Bird Calls API

REST API for Unity (or any client) to fetch bird call audio by **species** and optional **description** (old / sickly / healthy / baby). Recordings are sourced from [xeno-canto](https://xeno-canto.org/) (API v3). You need an API key from [xeno-canto.org/account](https://xeno-canto.org/account) to use the bird-calls endpoint.

## Run the API

### Prerequisites

- Python 3.10+

### Install and run

```bash
cd bird-sounds
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: **http://localhost:8000**
- OpenAPI docs: **http://localhost:8000/docs**

### Environment

| Variable       | Description              | Default |
|----------------|--------------------------|---------|
| `BIRD_XENOCANTO_API_KEY` | **Required.** xeno-canto API v3 key from [xeno-canto.org/account](https://xeno-canto.org/account) (registered members with verified email). | — |
| `BIRD_DEFAULT_LIMIT` | Default number of recordings per request | 10 |
| `BIRD_MAX_LIMIT`     | Maximum allowed `limit`  | 50      |

Use a `.env` file in the project root or set env vars before starting. Without `BIRD_XENOCANTO_API_KEY`, `GET /api/bird-calls` returns 503.

---

## Calling from Unity

### Endpoint

```
GET /api/bird-calls?species={species}&description={description}&limit={limit}&type={type}
```

| Parameter     | Required | Description |
|---------------|----------|-------------|
| `species`     | Yes      | Species name (e.g. `Parus major` or common name). |
| `description` | No       | One of: `old`, `sickly`, `healthy`, `baby`. Maps to song/call where applicable. |
| `limit`       | No       | Max recordings to return (1–50). Default 10. |
| `type`        | No       | Override: `song` or `call`. |

### Response

JSON array of recordings, each with:

- `id` – xeno-canto recording ID  
- `species` – scientific name  
- `type` – `song` or `call`  
- `url` – direct URL to the audio file (MP3)  
- `duration` – length in seconds  
- `license` – e.g. CC BY-NC-SA 4.0  
- `quality` – xeno-canto quality grade if present  

### Example C# (Unity)

```csharp
using UnityEngine;
using UnityEngine.Networking;
using System.Collections;

public class BirdCallsClient : MonoBehaviour
{
    const string BaseUrl = "http://localhost:8000";

    public IEnumerator FetchBirdCalls(string species, string description, int limit,
        System.Action<BirdCallEntry[]> onSuccess, System.Action<string> onError)
    {
        var query = $"{BaseUrl}/api/bird-calls?species={UnityWebRequest.EscapeURL(species)}&limit={limit}";
        if (!string.IsNullOrEmpty(description))
            query += "&description=" + UnityWebRequest.EscapeURL(description);

        using (var req = UnityWebRequest.Get(query))
        {
            yield return req.SendWebRequest();
            if (req.result != UnityWebRequest.Result.Success)
            {
                onError?.Invoke(req.error);
                yield break;
            }

            var wrapper = JsonUtility.FromJson<BirdCallsResponse>("{\"recordings\":" + req.downloadHandler.text + "}");
            onSuccess?.Invoke(wrapper.recordings);
        }
    }

    public IEnumerator DownloadAudioClip(string url, System.Action<AudioClip> onLoaded)
    {
        using (var req = UnityWebRequestMultimedia.GetAudioClip(url, AudioType.MP3))
        {
            yield return req.SendWebRequest();
            if (req.result == UnityWebRequest.Result.Success)
                onLoaded?.Invoke(DownloadHandlerAudioClip.GetContent(req));
        }
    }

    [System.Serializable]
    struct BirdCallsResponse { public BirdCallEntry[] recordings; }

    [System.Serializable]
    public struct BirdCallEntry
    {
        public string id;
        public string species;
        public string type;
        public string url;
        public float duration;
        public string license;
        public string quality;
    }
}
```

Use `FetchBirdCalls` to get the list, then for each `BirdCallEntry` use `DownloadAudioClip(entry.url, ...)` to load the clip. Respect each recording’s `license` and show attribution (e.g. in credits) as required by xeno-canto and the recordists.

---

## Licence and attribution

Recordings are from [xeno-canto](https://xeno-canto.org/). Each response includes a `license` field. You must comply with the stated licence (often Creative Commons) and give appropriate credit to the recordist in your project (e.g. in Unity credits or an about screen).
