using System.Collections;
using System.Text;
using TMPro;
using UnityEngine;
using UnityEngine.Networking;

[System.Serializable]
public class SubmitPayload
{
    public string player;
    public string choice;
    public bool use_bot;
}

[System.Serializable]
public class TurnState
{
    public int round;
    public string player1_choice;
    public string player2_choice;
    public string last_result;
}

public class Gamerunner : MonoBehaviour
{
    private const string BaseUrl = "http://127.0.0.1:5000";
    private const float PollIntervalSeconds = 2.0f;

    public TMP_Text statusText;
    public bool useBot = true;

    private int lastLoggedRound = -1;
    private string lastLoggedResult = "";
    private string lastLoggedP1 = "";
    private string lastLoggedP2 = "";

    private void Start()
    {
        if (statusText != null)
        {
            statusText.text = "Connecting to server...";
        }
        StartCoroutine(PollStatusRoutine());
    }

    // P1 按钮绑定方法
    public void SubmitP1Cooperate() => SubmitChoice("P1", "Cooperate");
    public void SubmitP1Defect() => SubmitChoice("P1", "Defect");

    // 模拟 P2 按钮绑定方法
    public void SubmitP2Cooperate() => SubmitChoice("P2", "Cooperate");
    public void SubmitP2Defect() => SubmitChoice("P2", "Defect");

    public void SubmitChoice(string player, string choice)
    {
        StartCoroutine(PostChoice(player, choice));
    }

    private IEnumerator PollStatusRoutine()
    {
        while (true)
        {
            yield return GetStatus();
            yield return new WaitForSeconds(PollIntervalSeconds);
        }
    }

    private IEnumerator PostChoice(string player, string choice)
    {
        var payload = new SubmitPayload { player = player, choice = choice, use_bot = useBot };
        string json = JsonUtility.ToJson(payload);
        byte[] bodyRaw = Encoding.UTF8.GetBytes(json);

        using var req = new UnityWebRequest($"{BaseUrl}/submit", "POST");
        req.uploadHandler = new UploadHandlerRaw(bodyRaw);
        req.downloadHandler = new DownloadHandlerBuffer();
        req.SetRequestHeader("Content-Type", "application/json");

        yield return req.SendWebRequest();

        if (req.result == UnityWebRequest.Result.Success && req.downloadHandler != null && !string.IsNullOrWhiteSpace(req.downloadHandler.text))
        {
            var state = JsonUtility.FromJson<TurnState>(req.downloadHandler.text);
            if (state != null)
            {
                LogStateIfChanged(state, prefix: "After Submit");
            }
            else
            {
                Debug.LogWarning($"[POST] Invalid JSON: {req.downloadHandler.text}");
            }
        }
        else
        {
            Debug.LogError($"POST failed ({req.responseCode}): {req.error}");
        }
    }

    private IEnumerator GetStatus()
    {
        using var req = UnityWebRequest.Get($"{BaseUrl}/status");
        yield return req.SendWebRequest();

        if (req.result == UnityWebRequest.Result.Success && req.downloadHandler != null && !string.IsNullOrWhiteSpace(req.downloadHandler.text))
        {
            var state = JsonUtility.FromJson<TurnState>(req.downloadHandler.text);
            if (state != null)
            {
                LogStateIfChanged(state, prefix: "Poll");
            }
            else
            {
                Debug.LogWarning($"[GET] Invalid JSON: {req.downloadHandler.text}");
            }
        }
        else
        {
            Debug.LogError($"GET failed ({req.responseCode}): {req.error}");
        }
    }

    private void LogStateIfChanged(TurnState state, string prefix)
    {
        string p1 = string.IsNullOrEmpty(state.player1_choice) ? "None" : state.player1_choice;
        string p2 = string.IsNullOrEmpty(state.player2_choice) ? "None" : state.player2_choice;
        string result = string.IsNullOrEmpty(state.last_result) ? "Waiting..." : state.last_result;

        if (state.round != lastLoggedRound || result != lastLoggedResult || p1 != lastLoggedP1 || p2 != lastLoggedP2)
        {
            lastLoggedRound = state.round;
            lastLoggedResult = result;
            lastLoggedP1 = p1;
            lastLoggedP2 = p2;

            Debug.Log($"[{prefix}] Round: {state.round} | P1: {p1} | P2: {p2} | Last: {result}");
            UpdateStatusText(state.round, p1, p2, result);
        }
    }

    private void UpdateStatusText(int round, string p1, string p2, string result)
    {
        if (statusText == null) return;

        statusText.text = $"Round: {round}\nP1: {p1} | P2: {p2}\nResult: {result}";
    }
}
