export const getFormatDate = (dateString: string): string => {
  if (!dateString) return '';

  try {
    return new Intl.DateTimeFormat('ru-RU', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false,
    }).format(new Date(dateString));
  } catch (error) {
    console.error('Ошибка при форматировании даты:', error);
    return dateString;
  }
};
