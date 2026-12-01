const { withModel } = require('./models');

const hotel = { slug: 'kolomna', name: 'Гостиница «Коломна»' };

// Replace known project photos in both the API and the Pages snapshot.
// Paths supplied by other datasets pass through as stored.
const photoReplacements = new Map([
  ['media/photos/marshrut1.jpg', 'media/about-1.jpg'],
  ['media/photos/marshrut2.jpg', 'media/photos/marinkina-bashnya.jpg'],
  ['media/photos/marshrut3.jpg', 'media/photos/kolomna-kalachi.webp'],
  ['media/photos/marshrut4.jpg', 'media/photos/mesto13_1.jpg'],
  ['media/photos/marshrut5.jpg', 'media/photos/mesto5_2.jpg'],
  ['media/photos/mesto2_2.jpg', 'media/photos/pastila-factory-courtyard.webp'],
  ['media/photos/mesto3_2.jpg', 'media/photos/kremlin-wall-at-dusk.webp'],
  ['media/photos/mesto4_1.jpg', 'media/photos/IMG_0365.PNG'],
  ['media/photos/mesto14_1.jpg', 'media/photos/dushistye-radosti-entrance.webp']
]);

function photoUrl(url) {
  const replacement = photoReplacements.get(url?.replace(/^\//, ''));
  return replacement ? (url.startsWith('/') ? '/' : '') + replacement : url;
}

function numberOrNull(value) {
  return value == null ? null : Number(value);
}

function placeData(place) {
  return {
    ...withModel(place),
    image_url: photoUrl(place.image_url),
    image_2_url: photoUrl(place.image_2_url),
    latitude: numberOrNull(place.latitude),
    longitude: numberOrNull(place.longitude),
    place_type_id: numberOrNull(place.place_type_id),
    is_partner: /кафе.*партн[её]р/i.test(place.type_name || ''),
    ...(place.name === hotel.name ? { hotel_slug: hotel.slug } : {})
  };
}

function routeData(route) {
  return { ...route, image_url: photoUrl(route.image_url), length_km: numberOrNull(route.length_km) };
}

function queryValue(value) {
  return typeof value === 'string' ? value.trim().toLowerCase() : '';
}

module.exports = { hotel, numberOrNull, placeData, routeData, queryValue };
