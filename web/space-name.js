// Turn whatever was typed into "username/space", or null if it can't work.
export function parseSpaceName(input) {
  const value = input.replace(/\s+/g, "").replace(/\/+$/, "");
  if (/^https:\/\/[\w-]+\.hf\.space$/.test(value)) return value;

  const path = value.replace(/^(https?:\/\/)?huggingface\.co\/spaces\//, "");
  const match = path.match(/^([\w.-]+\/[\w.-]+)(\/(tree|blob)\/.*)?$/);
  return match ? match[1] : null;
}
