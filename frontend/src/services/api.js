export async function fetchApi(endpoint, options = {}) {
  const url = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  const res = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  });

  const contentType = res.headers.get('content-type');
  if (contentType && contentType.includes('application/json')) {
    const data = await res.json();
    if (!res.ok) {
      const err = new Error(data.message || data.error || 'API Request Failed');
      err.status = res.status;
      err.data = data;
      throw err;
    }
    return data;
  }

  if (!res.ok) {
    throw new Error(`HTTP Error: ${res.status}`);
  }
  return res;
}

export const SAMPLES = {
  'Diabetes, peanut allergy': {
    age: 45,
    gender: 'Female',
    weight_kg: 72,
    height_cm: 160,
    disease_type: 'Diabetes',
    severity: 'Moderate',
    activity_level: 'Sedentary',
    dietary_tags: 'Non-Vegetarian',
    dietary_restrictions: 'Low_Sugar',
    allergies: 'Peanut',
    preferred_cuisine: 'Malaysian',
    meal_type_filter: 'Lunch'
  },
  'Obesity, vegetarian': {
    age: 34,
    gender: 'Male',
    weight_kg: 104,
    height_cm: 172,
    disease_type: 'Obesity',
    severity: 'Severe',
    activity_level: 'Moderate',
    dietary_tags: 'Vegetarian',
    dietary_restrictions: 'None',
    allergies: 'Dairy',
    preferred_cuisine: 'Indian',
    meal_type_filter: 'Dinner'
  },
  'Hypertension, gluten allergy': {
    age: 58,
    gender: 'Male',
    weight_kg: 80,
    height_cm: 175,
    disease_type: 'Hypertension',
    severity: 'Mild',
    activity_level: 'Active',
    dietary_tags: 'Vegetarian',
    dietary_restrictions: 'Low_Sodium',
    allergies: 'Gluten',
    preferred_cuisine: 'Italian',
    meal_type_filter: 'Snack'
  }
};
