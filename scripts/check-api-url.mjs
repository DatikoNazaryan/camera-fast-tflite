// EAS runs this after installing dependencies and before bundling the APK.
if (process.env.EAS_BUILD_PROFILE !== 'development') {
  const value = process.env.EXPO_PUBLIC_API_URL?.trim();
  let url;
  try {
    url = new URL(value);
  } catch {
    throw new Error('Set EXPO_PUBLIC_API_URL in the EAS build environment to your deployed backend URL.');
  }
  if (url.protocol !== 'https:' || url.hostname === 'YOUR-SERVICE.onrender.com') {
    throw new Error('EXPO_PUBLIC_API_URL must be the real HTTPS backend URL.');
  }
}
