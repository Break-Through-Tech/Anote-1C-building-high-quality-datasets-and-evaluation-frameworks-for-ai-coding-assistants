// Offline prototype. Accepts the existing PPTX extractor's JSON on standard input.
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

export function slideEvidence({ slides }, budget = 4500) {
    const result = {
        rendered_layout_unavailable: true,
        slides: slides.map(({ part, embedded_images, tables, charts }) => ({
            part, embedded_images, tables, charts, text: "", truncated: true,
        })),
    };
    const bytes = () => Buffer.byteLength(JSON.stringify(result), "utf8");
    let available = budget - bytes();
    if (available < 0) {
        throw new Error("Slide inventory does not fit the evidence budget");
    }
    for (const [index, source] of slides.entries()) {
        const target = result.slides[index];
        const text = source.text.join("\n");
        const share = Math.floor(available / (slides.length - index));
        const before = bytes();
        let used = 0;
        const characters = [];
        for (const character of text) {
            const size = Buffer.byteLength(JSON.stringify(character), "utf8") - 2;
            if (used + size > share) break;
            used += size;
            characters.push(character);
        }
        target.text = characters.join("");
        target.truncated = target.text !== text;
        available -= bytes() - before;
    }
    return result;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
    process.stdout.write(JSON.stringify(slideEvidence(JSON.parse(readFileSync(0, "utf8")))));
}
