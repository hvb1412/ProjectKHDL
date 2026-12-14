const baseUrl = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000')
  .trim()
  .replace(/\/+$/, '');

async function request(path, body) {
  const options = body === undefined
    ? {}
    : {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    };

  let response;
  try {
    response = await fetch(`${baseUrl}/api/v1${path}`, options);
  } catch {
    throw new Error('Không kết nối được API. Kiểm tra backend và URL trong frontend/.env.');
  }

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    if (typeof error.detail === 'string') {
      throw new Error(error.detail);
    }
    if (response.status === 422) {
      throw new Error('Thông tin nhập chưa hợp lệ. Vui lòng kiểm tra lại hồ sơ.');
    }
    throw new Error(`API trả về lỗi ${response.status}. Vui lòng thử lại.`);
  }

  return response.json();
}

export function getModels() {
  return request('/models');
}

export function predict(modelId, profile) {
  return request('/predict', { model_id: modelId, profile });
}

export function getClusters(profile) {
  return request('/cluster', profile);
}

export function getClusterBackground() {
  return request('/cluster-background');
}
