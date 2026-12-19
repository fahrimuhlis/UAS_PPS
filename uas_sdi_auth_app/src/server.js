const path = require('path');
const express = require('express');
const cors = require('cors');
const cookieParser = require('cookie-parser');
const { PORT } = require('./config/constants');
const { initDatabase } = require('./db/database');
const apiRoutes = require('./routes/api');

initDatabase();

const app = express();
app.use(cors({ origin: true, credentials: true }));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(cookieParser());

// Serve static frontend and uploaded profile photos
app.use('/uploads', express.static(path.join(__dirname, '..', 'uploads')));
app.use(express.static(path.join(__dirname, '..', 'public')));

// Mount SOA REST API v1
app.use('/api/v1', apiRoutes);

app.get('/health', (req, res) => {
  res.json({ status: 'OK', service: 'ContentHub Auth & Account SOA API' });
});

if (require.main === module) {
  app.listen(PORT, () => {
    console.log(`ContentHub SOA Server running at http://localhost:${PORT}`);
  });
}

module.exports = app;
