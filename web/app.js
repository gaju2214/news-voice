import { parseSpaceName } from "./space-name.js";

const CLIENT_URL ="https://cdn.jsdelivr.net/npm/@gradio/client@2.9.0/dist/index.min.js";

const SAMPLES = {
  hi: "नमस्कार, आप देख रहे हैं आज की बड़ी ख़बरें। मौसम विभाग ने अगले 2 दिनों में भारी बारिश की चेतावनी दी है।",
  mr: "नमस्कार, आपण पाहत आहात आजच्या ठळक बातम्या. हवामान विभागाने पुढील 2 दिवसांत मुसळधार पावसाचा इशारा दिला आहे.",
};

const $ = (id) => document.getElementById(id);
const choice = (name) => document.querySelector(`input[name="${name}"]:checked`).value;

// Remember the connection settings between visits.
for (const id of ["space", "token"]) {
  $(id).value = localStorage.getItem(id) ?? "";
  $(id).addEventListener("input", () => localStorage.setItem(id, $(id).value.trim()));
}
$("settings").open = !$("space").value || !$("token").value;

function updateCount() {
  $("count").textContent = `${$("text").value.length} / 1500`;
}
$("text").addEventListener("input", updateCount);

$("sample").addEventListener("click", () => {
  $("text").value = SAMPLES[choice("language")];
  updateCount();
});

for (const radio of document.querySelectorAll('input[name="voice"]')) {
  radio.addEventListener("change", () => ($("custom").hidden = choice("voice") !== "custom"));
}

function setStatus(message, isError = false) {
  $("status").textContent = message;
  $("status").classList.toggle("error", isError);
}

$("form").addEventListener("submit", async (event) => {
  event.preventDefault();

  const space = parseSpaceName($("space").value);
  const token = $("token").value.trim();
  const text = $("text").value.trim();
  const voice = choice("voice");
  const file = $("ref-audio").files[0];
  const refText = $("ref-text").value.trim();

  if (!$("space").value.trim() || !token) {
    $("settings").open = true;
    return setStatus("Fill in the Space name and token first.", true);
  }
  if (!space) {
    $("settings").open = true;
    return setStatus("Space name must include your username, like username/news-voice.", true);
  }
  if (!text) return setStatus("Type a news script first.", true);
  if (voice === "custom" && (!file || !refText)) {
    return setStatus("Add your recording and type exactly what it says.", true);
  }

  $("generate").disabled = true;
  $("result").hidden = true;
  setStatus("Connecting… (the first time can take a few minutes while the Space wakes up)");

  try {
    const { Client, handle_file } = await import(CLIENT_URL);
    const app = await Client.connect(space, { token });

    setStatus("Generating voice…");
    const response = await app.predict("/synthesize", [
      text,
      choice("language"),
      voice,
      voice === "custom" ? handle_file(file) : null,
      voice === "custom" ? refText : "",
    ]);

    // The Space is private, so the audio has to be fetched with the token.
    const audio = await fetch(response.data[0].url, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!audio.ok) throw new Error(`Could not download the audio (HTTP ${audio.status}).`);

    if ($("player").src) URL.revokeObjectURL($("player").src);
    const url = URL.createObjectURL(await audio.blob());
    $("player").src = url;
    $("download").href = url;
    $("result").hidden = false;
    setStatus("Done.");
  } catch (error) {
    console.error(error);
    setStatus(`Failed: ${error?.message || error?.title || "unknown error"}`, true);
  } finally {
    $("generate").disabled = false;
  }
});
