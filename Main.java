public class Main {
    public static int add(int a, int b) {
        return a + b;
    }

    public static void main(String[] args) throws Exception {
        if (args == null || args.length <= 0 || args.length > 3) {
            System.out.println("Usage: java Main $name $number_a $number_b");
            throw new Exception("Wrong number of arguments provided!");
        }
        String name = args[0];
        int a = Integer.parseInt(args[1]);
        int b = Integer.parseInt(args[2]);

        System.out.println("Hello " + name);
        System.out.println("The results of add is: " + Main.add(a, b));
    }
}
