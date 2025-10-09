var config = {
    width: 800,
    height: 600,
    type: Phaser.AUTO,
    parent: 'phaser-example',
    scene: {
        create: create,
        update: update
    }
};

var game = new Phaser.Game(config);
var graphics;
var circle;
var pointerCircle;
var a = 0;

function create() {
    graphics = this.add.graphics({
        fillStyle: {
            color: 0xaa0000
        }
    });

    circle = new Phaser.Geom.Circle(0, 0, 120);

    pointerCircle = new Phaser.Geom.Circle(400, 300, 60);

    this.input.on('pointermove', function(pointer) {

        pointerCircle.x = pointer.x;
        pointerCircle.y = pointer.y;

    });
}

function update() {
    a += 0.005;

    if (a > Math.PI * 4) {
        a -= Math.PI * 4;
    }

    circle.x = 400 - Math.cos(a / 2) * 400;
    circle.y = 300 - Math.sin(a * 2) * 300;

    graphics.clear();
    graphics.fillStyle(0xffffff);
    graphics.lineStyle(2, 0xffff00);
    graphics.strokeCircleShape(pointerCircle);
    graphics.strokeCircleShape(circle);

    var points = Phaser.Geom.Intersects.GetCircleToCircle(circle, pointerCircle);
    points.forEach((el) => {
        graphics.fillPointShape(el, 15);
    });
}