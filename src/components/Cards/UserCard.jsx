import React from 'react';
import { Card, CardBody } from 'reactstrap';

export default class UserCard extends React.Component {
    render() {
        console.log(this.props.users)
        if (this.props.users !== undefined) {
            console.log(this.props.users)
            return (
                <>
                    {this.props.users && this.props.users.length>0 &&
                        this.props.users.map((user, key) => {
                            return (
                                <Card className="card-user" key={`user-${key}`}>
                                    <CardBody>
                                        <div className="author">
                                            <img
                                                style={{ border: "unset", width: "48px", height: "48px" }}
                                                alt="..."
                                                className="avatar border-gray"
                                                src={require("assets/img/default-avatar.png")}
                                            />
                                            <h5 className="title">{user.name}</h5>
                                            <dl>
                                                <dt style={{ textAlign: "left" }}>Age:</dt>
                                                <dd>{user.age}</dd>
                                            </dl>
                                        </div>
                                    </CardBody>
                                </Card>
                            )
                        })
                    }
                </>
            )
        }
        return (
            <>no records</>
        )

    }
} 