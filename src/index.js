import React from 'react';
import ReactDOM from 'react-dom/client';
import 'index.css';
import UserCard from 'components/Cards/UserCard'


import 'bootstrap/dist/css/bootstrap.min.css';

class App extends React.Component {
  componentDidMount() {
  }

  render() {
    let users = [{
      "name": "Samuel",
      "age": 30
    }, {
      "name": "Zhihao",
      "age": 22
    }]
    return (
      <>
        <UserCard
          users={users} />
      </>
    )
  }
}


const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

// If you want to start measuring performance in your app, pass a function
// to log results (for example: reportWebVitals(console.log))
// or send to an analytics endpoint. Learn more: https://bit.ly/CRA-vitals
// reportWebVitals();
