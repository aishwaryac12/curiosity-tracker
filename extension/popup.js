// document.getElementById("save").addEventListener("click", async ()=>{const [tab]=await chrome.tabs.query({active:true,currentWindow:true}); console.log("Save",tab.url);});

const button = document.getElementById("save");

button.addEventListener("click", async () => {

    const [tab] = await chrome.tabs.query({
        active: true,
        currentWindow: true
    });

    const payload = {
        title: tab.title,
        url: tab.url,
        description: tab.title,
        user_id: 1
    };

    try {

        const response = await fetch(
            "http://127.0.0.1:8000/api/saved_items",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)
            }
        );

        if (response.ok) {

            document.getElementById("status").innerText =
                "Saved ✅";

        } else {

            document.getElementById("status").innerText =
                "Failed ❌";
        }

    } catch (error) {

        document.getElementById("status").innerText =
            "Backend not running";
    }

});