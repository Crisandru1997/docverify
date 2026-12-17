const MAX_SIZE    = 20 * 1024 * 1024;
const ALLOWED_EXT = new Set(['.pdf', '.docx', '.doc', '.jpg', '.jpeg', '.png', '.tiff', '.tif']);

function ext(name) {
  return name.slice(name.lastIndexOf('.')).toLowerCase();
}

export function fileError(file) {
  if (file.size > MAX_SIZE) return 'Supera el límite de 20 MB';
  if (!ALLOWED_EXT.has(ext(file.name))) return 'Formato no soportado';
  return null;
}
