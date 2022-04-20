import React from "react";
import { Button } from "reactstrap";

class RequestButton extends React.Component {

    render() {
        return (
            <div className="text-center">
                {this.props.sendingRequest &&
                    <Button
                        color="success"
                        className="btn-round"
                        disabled={this.props.disabled}
                    >
                        {this.props.diagramMode ? "Add a user" : "Remove a"}
                    </Button>
                }
            </div>
        )
    }
}

export default RequestButton;