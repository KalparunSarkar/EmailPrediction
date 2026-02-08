const path = require("path");

module.exports = {
  mode: "development",
  entry: "./src/taskpane.js",
  output: {
    path: path.resolve(__dirname, "dist"),
    filename: "taskpane.js"
  },
  devServer: {
    static: {
      directory: path.join(__dirname, "public")
    },
    port: 3000,
    https: false
  }
};
