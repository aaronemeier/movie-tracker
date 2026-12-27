/* eslint-disable @typescript-eslint/no-require-imports */
const axios = require("axios");

const BACKEND_URL = process.env.E2E_BACKEND_URL || "http://127.0.0.1:8000";
const USERNAME = process.env.E2E_USERNAME || "admin";
const PASSWORD = process.env.E2E_PASSWORD || "password";

const resetSettings = () => {
  console.log(`Resetting environment E2E environment for ${BACKEND_URL} with username ${USERNAME}`);
  axios.post(`${BACKEND_URL}/auth/token/`,
    {
      "username": USERNAME,
      "password": PASSWORD
    }
  ).then(response => {
    axios.put(`${BACKEND_URL}/users/me/`, {
        "username": USERNAME,
        "send_notifications": false,
        "send_daily_notifications": false,
        "calendar_enabled": false,
        "language": "en"
      }, {
        headers: {
          "Authorization": `Bearer ${response.data.access}`
        }
      }
    ).then(() => {
        console.log("Done.");
    }).catch(console.error)
  }).catch(console.error)
}

resetSettings();
