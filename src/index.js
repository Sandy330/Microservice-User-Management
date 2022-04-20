import React from 'react';
import ReactDOM from 'react-dom/client';
import 'index.css';
import UserCard from 'components/Cards/UserCard'
// import { Button } from 'reactstrap'


import 'bootstrap/dist/css/bootstrap.min.css';
// import { AvForm, AvField, AvGroup, AvInput, AvFeedback, AvRadioGroup, AvRadio, AvCheckboxGroup, AvCheckbox } from 'availity-reactstrap-validation';

class App extends React.Component {
  constructor(props) {
    super(props);
    this.state = {
      users: []
    }
  }
  componentDidMount() {
    this.init_users()
  }
  init_users = () => {
    const users = []
    users.push({
      "name": "Samuel",
      "age": 30
    })
    users.push({
      "name": "Zhihao",
      "age": 22
    })
    this.setState({ users })
  }

  onValidSubmit = (values) => {
    console.log(values)
  }
  onclick = () => {
    // call backend service API save a user
  }

  render() {
    return (
      <>
        <button onClick={() => {
          const localUsers = this.state.users
          localUsers.push({ "name": "zhangsan", "age": 15 })
          this.setState({ users: localUsers })
        }}>Add a User</button>
        <UserCard
          users={this.state.users} />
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
