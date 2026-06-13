// utils/masking.ts

// sa•••@gmail.com — violet characters
export const maskEmail = (email: string): string => {
  if (!email?.includes('@')) return '••••@••••';
  const [local, domain] = email.split('@');
  const show = Math.min(2, local.length);
  const dots = '•'.repeat(Math.max(3, local.length - show));
  return `${local.slice(0, show)}${dots}@${domain}`;
};

// +92 ••••••67 — violet characters
export const maskPhone = (phone: string): string => {
  if (!phone) return '•••• ••••';
  const digits = phone.replace(/\D/g, '');
  if (digits.length < 7) return '•'.repeat(digits.length);
  const countryLen = digits.length > 10 ? digits.length - 10 : 0;
  const country = digits.slice(0, countryLen);
  const mid = '•'.repeat(digits.length - countryLen - 2);
  const last2 = digits.slice(-2);
  return country ? `+${country} ${mid}${last2}` : `${mid}${last2}`;
};

export const buildMapsUrl = (lat: number, lng: number): string =>
  `https://www.google.com/maps?q=${lat},${lng}`;
