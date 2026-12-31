/** Hand the browser a text file to save, as `fileName`. */
export function saveTextFile(text, fileName, type = 'text/plain;charset=utf-8') {
  const blob = new Blob([text], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = fileName;
  document.body.append(link);
  link.click();
  link.remove();
  // Long enough for the browser to start the download
  window.setTimeout(() => URL.revokeObjectURL(url), 60_000);
}
