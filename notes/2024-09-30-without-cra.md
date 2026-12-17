---
title: "[web] without CRA"
---

## 0. What is CRA? & Why without CRA?

**CRA**; **C**reate **R**eact **A**pp

CRA is a CLI tool designed to automate complex configurations like webpack, babel, and development servers needed for developing React apps with a single command.

The main goal of this study is to get advanced understanding of bundler tools and the web. Below are aspects easily overlooked when using CRA:

> - why code splitting and caching strategies are needed?
> - why unknown `anonymous.js` script files are made at build time?

This learning log follows [프론트맨](https://www.youtube.com/@user-fw2se9ms4i)'s *CRA없이 react앱 구성하기* lecture.

---

## 1. Primitive React App without Babel and Webpack

First, simply setup `index.html` file with basic HTML structure, using CDN to load `React` and `ReactDOM` packages from [Unpkg.com](https://unpkg.com/).

```html
<!DOCTYPE html>
<html>
  <head>
    <title>React App without CRA</title>
    <script src="https://unpkg.com/react@18.3.1/umd/react.production.min.js"></script>
    <script src="https://unpkg.com/react-dom@18.3.1/umd/react-dom.production.min.js"></script>
  </head>
  <body>
    <div id="root"></div>
  </body>
</html>
```

Now, we can see scripts are loaded properly in the Network tab:
![img-description](/images/withoutCRA1_img/cdnLoad.png)

Also, we can check in console that `React` and `ReactDOM` are properly assigned to the global object:
![img-description](/images/withoutCRA1_img/globalObj.png)

Using CRA, `index.js` is made like below:

```js
//index.js
import React from "react";
import ReactDOM from "react-dom/client";
import "./index.css";
import App from "./App";
import reportWebVitals from "./reportWebVitals";

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

reportWebVitals();
```

Applying it directly into a `<script>` tag in `index.html`:

```html
<!DOCTYPE html>
<html>
  <head>
    <title>React App without CRA</title>
    <script src="https://unpkg.com/react@18.3.1/umd/react.production.min.js"></script>
    <script src="https://unpkg.com/react-dom@18.3.1/umd/react-dom.production.min.js"></script>
  </head>
  <body>
    <div id="root"></div>
    <script>
      const App = () => {
        return <h1>HELLO REACT WORLD</h1>;
      };
      const root = ReactDOM.createRoot(document.getElementById("root"));
      root.render(
        <React.StrictMode>
          <App />
        </React.StrictMode>
      );
    </script>
  </body>
</html>
```

> - define App component
> - show text in h1 tag
> - find element which has id 'root' in index.html
> - assign it to variable 'root'
> - render `<App />` component in root

Contrary to expectations, a syntax error occurs because `<tag>` is JSX, not standard JavaScript:
![img](/images/withoutCRA1_img/syntaxError.png)

So we create components without JSX using `React.createElement(tag, props, children)`:

```html
...
<script>
  const App = () => React.createElement('h1', null, "Hello React World!");
  ReactDOM.render(
    React.createElement(App),
    document.getElementById("root")
  );
</script>
...
```

Now the message renders properly:
![img](/images/withoutCRA1_img/helloReact.png)

We can write React without JSX, but as applications grow more complex, defining components manually becomes tedious—so we use a transpiler like Babel.

---

## 2. Use Babel (CDN)

Babel is also available via CDN:

```html
<script src="https://unpkg.com/@babel/standalone@7.24.10/babel.min.js"></script>
```

![img](/images/withoutCRA2_img/babelLoad.png)

Trying JSX directly still causes a syntax error unless we mark the script with `type="text/babel"`:

```html
...
const App = () => <h1>Hello React World with JSX!</h1>;
ReactDOM.render(<App />, document.getElementById("root"));
...
```

![img](/images/withoutCRA2_img/stillError.png)

```html
<script type="text/babel"> //let browser know "this part should be transpiled"
```

Now JSX renders as expected:
![img](/images/withoutCRA2_img/JSXrender.png)

However, the console warns that in-browser Babel transformation is slow and meant only for development—scripts should be pre-transpiled at build time:
![img](/images/withoutCRA2_img/babelWarning.png)

---

## 3. Build-time Transpile

Install the Babel packages with `npm`:

> - `@babel/cli`: execute babel at build time
> - `@babel/core`: core babel compiler
> - `@babel/preset-react`: transpile React JSX syntax to JavaScript

```shell
npm install --save-dev @babel/cli @babel/core @babel/preset-react
```

![img](/images/withoutCRA3_img/afterNpm.png)

Because `node_modules` is large, exclude it in `.gitignore`.

Configure `.babelrc`:

```json
{
  "presets": ["@babel/preset-react"]
}
```

Move the script to `src/app.js` and add `"build": "babel src --out-dir dist"` to `package.json`:

```javascript
// src/app.js
const App = () => <h1>Hello React World with JSX!</h1>;
ReactDOM.render(<App />, document.getElementById("root"));
// -------> babel
// dist/app.js
const App = () => /*#__PURE__*/React.createElement("h1", null, "Hello React World with JSX!");
ReactDOM.render( /*#__PURE__*/React.createElement(App, null), document.getElementById("root"));
```

Update `index.html` to load `dist/app.js` (Babel CDN is no longer needed, and the console warning disappears):

```html
<!DOCTYPE html>
<html>
  <head>
    <title>React App without CRA</title>
    <script src="https://unpkg.com/react@18.3.1/umd/react.production.min.js"></script>
    <script src="https://unpkg.com/react-dom@18.3.1/umd/react-dom.production.min.js"></script>
  </head>
  <body>
    <div id="root"></div>
    <script src="dist/app.js"></script>
  </body>
</html>
```

---

## 4. Application of Webpack

In real-world projects, splitting code across modules helps maintainability, but serving many separate JS files creates excessive HTTP requests at runtime.

Suppose we split a simple calculator into 4 modules under `src/utils/` and import them in `src/app.js`:

```javascript
// @/src/utils/add.js
export const addNumbers = (num1, num2) => num1 + num2;
// @/src/utils/divide.js
export const divideNumbers = (num1, num2) => num1 / num2;
// @/src/utils/multiply.js
export const multiplyNumbers = (num1, num2) => num1 * num2;
// @/src/utils/subtract.js
export const subtractNumbers = (num1, num2) => num1 - num2;
```

```javascript
// @/src/app.js
import { addNumbers } from "./utils/add";
import { divideNumbers } from "./utils/divide";
import { multiplyNumbers } from "./utils/multiply";
import { subtractNumbers } from "./utils/subtract";

console.log(addNumbers(1,1));
console.log(divideNumbers(1,1));
console.log(multiplyNumbers(1,1));
console.log(subtractNumbers(1,1));

const App = () => <h1>This is React Calculator</h1>;
ReactDOM.render(<App />, document.getElementById("root"));
```

Without `type="module"`, importing throws an error:
![img](/images/withoutCRA4_img/importError.png)

Adding `type="module"` works:
![img](/images/withoutCRA4_img/goodResult.png)

However, the Network tab shows every module fetched as a separate HTTP request:
![img](/images/withoutCRA4_img/complexNetwork.png)

To minimize HTTP requests, we integrate separated modules with a bundler (**Webpack**):

```sh
npm install --save-dev webpack webpack-cli babel-loader
```

Configure `webpack.config.js`:

```js
// webpack.config.js
const path = require("path");

module.exports = {
    entry: "./src/app.js",
    output: {
        path: path.resolve(__dirname, "dist"),
        filename: "bundle.js",
    },
    module: {
        rules: [
            {
                test: /\.js$/,
                exclude: /node_modules/,
                use: {
                    loader: "babel-loader",
                },
            },
        ],
    },
};
```

Set `"build": "webpack"` in `package.json`, run `npm run build` (exclude `dist/*` in `.gitignore`), and point `index.html` to `dist/bundle.js`:

![img](/images/withoutCRA4_img/bundleLoad.png)

The number of loaded script requests drops to a single bundle. Running webpack without a mode also prints a warning:
![img](/images/withoutCRA4_img/webpackWarn.png)

---

## 5. Webpack Mode & Plugins

Webpack has a `mode` property in its config (`mode: "$mode"`):

- `production`: longer build time, code optimization (Tree Shaking, Code Splitting, Code Obfuscation, Constant Folding, etc.)
- `development`: no production optimization

### Plugin

Extension modules that perform additional tasks during the build process.

### `html-webpack-plugin`

Automatically updates HTML script references when bundled output filenames change (e.g., hashed filenames):

```shell
$ npm install --save-dev html-webpack-plugin
```

```js
const HtmlWebpackPlugin = require("html-webpack-plugin")
...
plugins: [
    new HtmlWebpackPlugin({
        template: "./index.html",
        filename: "index.html",
    }),
]
...
```
