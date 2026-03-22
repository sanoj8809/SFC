async function uploadFile() {
    const fileInput = document.getElementById("fileInput");
    const resultDiv = document.getElementById("result");

    if (!fileInput.files.length) {
        resultDiv.innerText = "⚠ Please select a file!";
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    try {
        const res = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        // 🔴 IMPORTANT: check response
        if (!res.ok) {
            throw new Error("Server error: " + res.status);
        }

        const data = await res.json();

        console.log("Response:", data); // Debug

        if (data.error) {
            resultDiv.innerText = "❌ " + data.error;
        } else {
            resultDiv.innerText =
                `📄 File: ${data.filename}
🔑 Hash: ${data.hash}
🛡 Status: ${data.status}`;
        }

    } catch (error) {
        console.error(error);
        resultDiv.innerText = "❌ Error: " + error.message;
    }
}