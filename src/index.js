import React from 'react';
import ReactDOM from 'react-dom/client';
import 'index.css';
import UserCard from 'components/Cards/UserCard'
import { Row } from "reactstrap";
import { faUser, faPlus } from '@fortawesome/free-solid-svg-icons'
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import AddUserModal from 'components/Modals/AddUserModal'
import DeleteResourceModal from 'components/Modals/DeleteResourceModal'

import 'bootstrap/dist/css/bootstrap.min.css';

class App extends React.Component {
  constructor(props) {
    super(props);
    this.state = {
      users: [],
      curUser: '',
      isAddUserModalOpen: false,
      isRemoveUserModalOpen: false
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

  addUser = (payload) => {
    let curUsers = this.state.users
    curUsers.push(payload)
    this.setState({ users: curUsers })
  }

  removeUser = (curUserName) => {
    console.log(curUserName + " will be removed")
    if (this.state.users.length !== undefined) {
      let curUsers = this.state.users.filter((u) => {
        return u.name !== curUserName
      })
      this.setState({
        isRemoveUserModalOpen: false,
        users: curUsers
      })
    }
  }

  render() {
    return (
      <>
        <Row>
          <UserCard
            key={"UserCard-0"}
            icon={<FontAwesomeIcon style={{ fontSize: "48px", color: "green" }} icon={faPlus} />}
            style={{ "textAlign": "center" }}
            size='3'
            removeOption={false}
            showButton={true}
            btnText="Create"
            user={{ name: "New User" }}
            onClick={() => {
              this.setState({
                isAddUserModalOpen: true
              })
            }}
          />
        </Row>
        <Row>
          {this.state.users.map((user, key) => {
            return (
              <UserCard
                key={`UserCard-` + key}
                icon={<FontAwesomeIcon style={{ fontSize: "48px", color: "green" }} icon={faUser} />}
                style={{ "textAlign": "center" }}
                size='3'
                removeOption={true}
                user={user}
                showButton={false}
                onClickRemove={() => {
                  this.setState({ curUser: user.name, isRemoveUserModalOpen: true })
                }}
              />
            )
          })}
          <DeleteResourceModal
            resource={this.state.curUser}
            isOpen={this.state.isRemoveUserModalOpen}
            close={() => { this.setState({ isRemoveUserModalOpen: false, curUser: '' }) }}
            handleDelete={() => this.removeUser(this.state.curUser)}
          />

          <AddUserModal
            isOpen={this.state.isAddUserModalOpen}
            close={() => { this.setState({ isAddUserModalOpen: false }) }}
            btnText="Create"
            addUser={this.addUser}
          />
        </Row>
      </>
    )
  }
}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <App />
);