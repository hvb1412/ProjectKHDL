export const DEFAULT_PROFILE = {
  age: 16,
  gender: 'female',
  platform_usage: 'Instagram',
  social_interaction_level: 'medium',
  daily_social_media_hours: 5,
  sleep_hours: 6.5,
  screen_time_before_sleep: 1.5,
  physical_activity: 1,
  academic_performance: 3,
  stress_level: 5,
  anxiety_level: 5,
};

export const FIELD_GROUPS = [
  {
    title: 'Thông tin chung',
    fields: [
      { name: 'age', label: 'Tuổi', min: 13, max: 19, step: 1, unit: 'tuổi' },
      { name: 'gender', label: 'Giới tính', options: { female: 'Nữ', male: 'Nam' } },
      {
        name: 'platform_usage', label: 'Nền tảng chính',
        options: { Instagram: 'Instagram', TikTok: 'TikTok', Both: 'Cả hai', Other: 'Khác' },
      },
      {
        name: 'social_interaction_level', label: 'Mức tương tác xã hội',
        options: { low: 'Thấp', medium: 'Trung bình', high: 'Cao' },
      },
    ],
  },
  {
    title: 'Thói quen hằng ngày',
    fields: [
      {
        name: 'daily_social_media_hours', label: 'Dùng mạng xã hội',
        min: 0, max: 10, step: 0.1, unit: 'giờ/ngày',
      },
      { name: 'sleep_hours', label: 'Thời gian ngủ', min: 3, max: 10, step: 0.1, unit: 'giờ/ngày' },
      {
        name: 'screen_time_before_sleep', label: 'Dùng màn hình trước khi ngủ',
        min: 0, max: 4, step: 0.1, unit: 'giờ',
      },
      {
        name: 'physical_activity', label: 'Vận động thể chất',
        min: 0, max: 3, step: 0.1, unit: 'giờ/ngày',
      },
    ],
  },
  {
    title: 'Học tập và tâm lý',
    fields: [
      { name: 'academic_performance', label: 'Điểm GPA', min: 1, max: 4, step: 0.01, unit: '/ 4' },
      { name: 'stress_level', label: 'Mức stress', min: 1, max: 10, step: 1, unit: '/ 10' },
      { name: 'anxiety_level', label: 'Mức lo âu', min: 1, max: 10, step: 1, unit: '/ 10' },
    ],
  },
];
