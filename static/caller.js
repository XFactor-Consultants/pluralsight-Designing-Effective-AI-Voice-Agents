// Virtual caller: replaces the microphone with pre-generated TTS lines.
// Between lines it streams silence, exactly like a quiet microphone would,
// so turn detection, interruptions, and idle timeouts all behave normally.
// Each line also plays through the speakers so screen recordings capture it.
(() => {
    const RATE = 24000;   // matches the playground's audio format
    const TICK_MS = 50;

    let line = null, pos = 0;          // the caller line being sent
    let timer = null, startedAt = 0, sentSamples = 0;
    let speaker = null, speakerSource = null;
    let lines = [];

    function takeSamples(n) {
        const out = new Int16Array(n);  // zeros = silence
        if (line) {
            const take = Math.min(n, line.length - pos);
            out.set(line.subarray(pos, pos + take));
            pos += take;
            if (pos >= line.length) line = null;
        }
        return out;
    }

    RealtimeDemo.prototype.startContinuousCapture = async function () {
        if (!this.isConnected || this.isCapturing) return;
        startedAt = performance.now();
        sentSamples = 0;
        timer = setInterval(() => {
            if (this.isMuted || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;
            const due = Math.floor((performance.now() - startedAt) / 1000 * RATE) - sentSamples;
            if (due <= 0) return;
            const n = Math.min(due, RATE);
            sentSamples += n;
            this.ws.send(JSON.stringify({ type: 'audio', data: Array.from(takeSamples(n)) }));
        }, TICK_MS);
        this.isCapturing = true;
        this.updateMuteUI();
    };

    RealtimeDemo.prototype.stopContinuousCapture = function () {
        if (!this.isCapturing) return;
        clearInterval(timer);
        timer = null;
        line = null;
        this.isCapturing = false;
    };

    async function play(id) {
        const buf = await (await fetch(`caller/${id}.pcm`)).arrayBuffer();
        const pcm = new Int16Array(buf);

        // Send to the agent (replaces any line still playing).
        line = pcm;
        pos = 0;

        // Play out loud for the recording.
        speaker = speaker || new AudioContext({ sampleRate: RATE });
        if (speakerSource) { try { speakerSource.stop(); } catch {} }
        const audio = speaker.createBuffer(1, pcm.length, RATE);
        const ch = audio.getChannelData(0);
        for (let i = 0; i < pcm.length; i++) ch[i] = pcm[i] / 32768;
        speakerSource = speaker.createBufferSource();
        speakerSource.buffer = audio;
        speakerSource.connect(speaker.destination);
        speakerSource.start();
    }

    function render(group) {
        const list = document.getElementById('callerLines');
        list.innerHTML = '';
        const shown = [...lines.filter(l => l.group === group), ...lines.filter(l => l.group === 'common')];
        shown.forEach((l, i) => {
            const b = document.createElement('button');
            b.className = 'mute-btn unmuted';
            b.style.cssText = 'margin:2px;text-align:left;font-size:0.8rem;';
            b.textContent = `${i + 1}. ${l.text}`;
            b.onclick = () => play(l.id);
            list.appendChild(b);
        });
        list.dataset.ids = JSON.stringify(shown.map(l => l.id));
    }

    document.addEventListener('DOMContentLoaded', async () => {
        const panel = document.createElement('div');
        panel.style.cssText = 'padding:0.5rem 1rem;border-top:1px solid #e1e5e9;';
        panel.innerHTML = '<strong>Caller</strong> <select id="callerGroup"></select>' +
            ' <span style="font-size:0.8rem;color:#666">click a line, or press its number key</span>' +
            '<div id="callerLines"></div>';
        document.querySelector('.controls').before(panel);

        lines = await (await fetch('caller/manifest.json')).json();
        const select = document.getElementById('callerGroup');
        [...new Set(lines.map(l => l.group))].filter(g => g !== 'common')
            .forEach(g => select.add(new Option(g, g)));
        select.onchange = () => render(select.value);
        render(select.value);

        document.addEventListener('keydown', (e) => {
            if (e.target.tagName === 'INPUT') return;
            const ids = JSON.parse(document.getElementById('callerLines').dataset.ids || '[]');
            const id = ids[e.key === '0' ? 9 : Number(e.key) - 1];
            if (id) play(id);
        });
    });
})();
