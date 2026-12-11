const button = document.getElementById("save");
const resultElement = document.getElementById("result");

button.addEventListener("click", async () => {
    button.disabled = true;
    resultElement.textContent = "Saving...";
    try {
        const [tab] = await chrome.tabs.query({
            active: true,
            currentWindow: true
        });

        const [{ result: description }] = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            func: () => document.body.innerText
        });

        const response = await fetch(
            "http://127.0.0.1:8000/api/saved_items",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    title: tab.title,
                    url: tab.url,
                    description,
                    user_id: 1
                })
            }
        );

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || `Request failed (${response.status})`);
        }

        resultElement.replaceChildren();
        const heading = document.createElement("h3");
        heading.textContent = "✅ Saved";
        resultElement.appendChild(heading);

        for (const [label, value] of [
            ["Topic", data.topic],
            ["Subtopic", data.subtopic],
            ["Depth", data.depth]
        ]) {
            const paragraph = document.createElement("p");
            const strong = document.createElement("strong");
            strong.textContent = `${label}: `;
            paragraph.append(strong, document.createTextNode(value));
            resultElement.appendChild(paragraph);
        }
    } catch (error) {
        resultElement.textContent = `❌ Save failed: ${error.message}`;
    } finally {
        button.disabled = false;
    }
});