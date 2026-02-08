Office.onReady(() => {
    Office.context.mailbox.addHandlerAsync(
      Office.EventType.ItemChanged,
      handleMailSelection
    );
  });
  
  function handleMailSelection() {
    const item = Office.context.mailbox.item;
  
    if (!item || !item.body) return;
  
    item.body.getAsync("text", (result) => {
      if (result.status === Office.AsyncResultStatus.Succeeded) {
        callSentimentAPI(result.value);
      }
    });
  }
  
  async function callSentimentAPI(text) {
    try {
      const response = await fetch("http://127.0.0.1:8000/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ text })
      });
  
      const data = await response.json();
      displaySentiment(data.sentiment);
  
    } catch (error) {
      document.getElementById("sentiment").innerText =
        "Error analyzing sentiment";
    }
  }
  
  function displaySentiment(sentiment) {
    const el = document.getElementById("sentiment");
  
    if (sentiment === "positive") {
      el.innerText = "🟢 Positive";
    } else if (sentiment === "negative") {
      el.innerText = "🔴 Negative";
    } else {
      el.innerText = "🟡 Neutral";
    }
  }
  