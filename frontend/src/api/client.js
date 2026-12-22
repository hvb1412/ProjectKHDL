const baseUrl = (import.meta.env.VITE_API_BASE_URL?.trim() || 'http://localhost:8000')
  .replace(/\/+$/, '');

async function request(path, body) {
  const options = body === undefined
    ? {}
    : {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    };

  const timeout = AbortSignal.timeout(12_000);
  let response;
  let payload;
  try {
    response = await fetch(`${baseUrl}/api/v1${path}`, { ...options, signal: timeout });
    payload = await response.json();
  } catch {
    if (timeout.aborted) {
      throw new Error('API phản hồi quá lâu. Vui lòng thử lại.');
    }
    if (!response) {
      throw new Error('Không kết nối được API. Kiểm tra backend và URL trong frontend/.env.');
    }
    if (response.ok) {
      throw new Error('API trả về dữ liệu không hợp lệ.');
    }
  }

  if (!response.ok) {
    if (typeof payload?.detail === 'string') {
      throw new Error(payload.detail);
    }
    if (response.status === 422) {
      throw new Error('Thông tin nhập chưa hợp lệ. Vui lòng kiểm tra lại hồ sơ.');
    }
    throw new Error(`API trả về lỗi ${response.status}. Vui lòng thử lại.`);
  }

  return payload;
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
