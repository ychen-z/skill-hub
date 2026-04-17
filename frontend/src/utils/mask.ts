export const maskEmail = (email: string): string => {
  const [name, domain] = email.split('@')
  if (!domain) return email
  const masked = name.length > 2 ? name[0] + '***' + name[name.length - 1] : name[0] + '***'
  return `${masked}@${domain}`
}

export const maskPhone = (phone: string): string => {
  if (phone.length !== 11) return phone
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}