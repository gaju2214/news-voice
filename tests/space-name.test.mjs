import test from "node:test";
import assert from "node:assert/strict";
import { parseSpaceName } from "../web/space-name.js";

test("accepts username/space and common ways of pasting it", () => {
  for (const input of [
    "gaju2214/news-voice",
    " gaju2214 / news-voice ",
    "gaju2214/news-voice/",
    "https://huggingface.co/spaces/gaju2214/news-voice",
    "huggingface.co/spaces/gaju2214/news-voice",
    "https://huggingface.co/spaces/gaju2214/news-voice/tree/main",
  ]) {
    assert.equal(parseSpaceName(input), "gaju2214/news-voice", input);
  }
});

test("keeps a direct .hf.space address", () => {
  assert.equal(
    parseSpaceName("https://gaju2214-news-voice.hf.space/"),
    "https://gaju2214-news-voice.hf.space",
  );
});

test("rejects names without a username", () => {
  for (const input of ["", "news-voice", "gaju2214", "hf_abc123"]) {
    assert.equal(parseSpaceName(input), null, input);
  }
});
